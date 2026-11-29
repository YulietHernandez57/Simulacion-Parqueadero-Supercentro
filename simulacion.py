"""Simulación reproducible de filas independientes. Unidades: minutos.
Ejecutar: python simulacion.py. No requiere SimPy ni acceso a internet.
"""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.stats import t as student, ttest_1samp

OUT = Path(__file__).resolve().parent / 'resultados'
OUT.mkdir(exist_ok=True)
P = np.array([.25,.20,.275,.275])
SERV = np.array([1.,3.,4.,6.])
INTER = np.array([3.,3.,5.,7.])
TIPOS = ['Rápido','Normal','Lento','Muy lento']
MEDIA = float(P @ SERV)
LAMBDA = float(1 / (P @ INTER))
HORIZONTE = 20000.
PILOTOS = 60
BIN = 200.
TPILOTO = 12000.

def simular(seed, c=3, modo='tipos', tasa=LAMBDA, p=P, duracion=HORIZONTE):
    """Poisson global + asignación uniforme independiente: flujos Poisson independientes.
    FCFS por cajero. Se generan todos los arribos antes del cierre; se drena su servicio.
    Para evitar censura, las estadísticas seleccionan por tiempo de llegada.
    """
    rng = np.random.default_rng(seed)
    a = np.cumsum(rng.exponential(1/tasa, int(duracion*tasa*1.5+1000)))
    while a[-1] < duracion:
        a = np.r_[a, a[-1]+np.cumsum(rng.exponential(1/tasa,1000))]
    a = a[a < duracion]
    n = len(a)
    tipo = rng.choice(4,n,p=p)
    caj = rng.integers(0,c,n)
    escala = SERV[tipo] if modo == 'tipos' else np.full(n,float(p@SERV))
    s = rng.exponential(escala)
    libre = np.zeros(c)
    inicio = np.empty(n)
    for i in range(n):
        k = caj[i]
        inicio[i] = max(a[i],libre[k])
        libre[k] = inicio[i]+s[i]
    d = pd.DataFrame({'llegada':a,'tipo':tipo,'cajero':caj+1,'servicio':s,'inicio':inicio,'salida':inicio+s})
    d['espera'] = d.inicio-d.llegada
    d['total'] = d.salida-d.llegada
    assert np.all(d.espera >= 0) and np.all(d.salida >= d.inicio)
    for _,g in d.groupby('cajero'):
        assert np.all(g.inicio.to_numpy()[1:] >= g.salida.to_numpy()[:-1]-1e-10)
    assert len(d) == d.groupby('tipo').size().sum()
    return d

def ic(x):
    x=np.asarray(x,dtype=float)
    m=float(x.mean())
    h=float(student.ppf(.975,len(x)-1)*x.std(ddof=1)/np.sqrt(len(x)))
    return m,h

def teorico(c,modo,tasa=LAMBDA,p=P):
    media=float(p@SERV)
    rho=tasa*media/c
    s2=2*float(p@(SERV**2)) if modo=='tipos' else 2*media**2
    wq=(tasa/c)*s2/(2*(1-rho)) if rho<1 else float('inf')
    return rho,wq

def resumen(d,warm,c,duracion=HORIZONTE):
    g=d[d.llegada>=warm]
    # Integral de ocupación exacta dentro del intervalo, no suma de servicios de la cohorte.
    ocupado=np.maximum(0,np.minimum(d.salida,duracion)-np.maximum(d.inicio,warm))
    # Integral exacta del número de usuarios esperando dentro de la ventana.
    area_cola=np.maximum(0,np.minimum(d.inicio,duracion)-np.maximum(d.llegada,warm)).sum()
    return {'espera':g.espera.mean(),'servicio':g.servicio.mean(),'total':g.total.mean(),
            'ocupacion':ocupado.sum()/(c*(duracion-warm)), 'usuarios':len(g),
            'lq_total':area_cola/(duracion-warm),'lq_por_cajero':area_cola/(c*(duracion-warm)),
            'prob_espera_mayor5':float((g.espera>5).mean())}

def main():
    # Pilotos independientes de las réplicas finales.
    pilotos=[simular(11000+i,duracion=TPILOTO) for i in range(PILOTOS)]
    edges=np.arange(0,TPILOTO+BIN,BIN)
    bloques=np.array([d.groupby(pd.cut(d.llegada,edges,right=False),observed=False).espera.mean().to_numpy() for d in pilotos])
    welch=np.nanmean(bloques,axis=0)
    suave=pd.Series(welch).rolling(5,center=True,min_periods=5).mean().to_numpy()
    referencia=float(np.mean(welch[-15:]))
    tolerancia=max(.2,.15*referencia)
    warm=None
    for j in range(2,len(suave)-6):
        if np.all(np.abs(suave[j:j+5]-referencia)<=tolerancia):
            warm=float(edges[j+5]) # descartar también las ventanas usadas en detección
            break
    if warm is None:
        raise RuntimeError('No se detectó calentamiento. Ampliar los pilotos; no forzar estabilidad.')
    # Comprobación final del piloto: al menos 80% de los últimos 10 suavizados válidos en banda.
    cola=suave[np.isfinite(suave)][-10:]
    assert np.mean(np.abs(cola-referencia)<=tolerancia)>=.8
    # Plan de tamaño muestral por precisión absoluta, usando variación ENTRE pilotos.
    valores=np.array([resumen(d,warm,3,TPILOTO)['espera'] for d in pilotos])
    sd=float(valores.std(ddof=1))
    replicas=20
    while student.ppf(.975,replicas-1)*sd/np.sqrt(replicas) > .1 and replicas < 300:
        replicas+=1
    # Nunca se identifica estabilidad usando la media del servicio: esta es iid desde el inicio.
    fig,ax=plt.subplots(figsize=(9,4))
    centros=(edges[:-1]+edges[1:])/2
    ax.plot(centros,welch,alpha=.4,label='Media entre 60 pilotos por bloque de 200 min')
    ax.plot(centros,suave,label='Media móvil de 5 bloques')
    ax.axhspan(referencia-tolerancia,referencia+tolerancia,color='green',alpha=.12,label='Banda de referencia')
    ax.axvline(warm,color='red',ls='--',label=f'Corte seleccionado {warm:.0f} min')
    ax.set(xlabel='Tiempo simulado (min)',ylabel='Espera media (min)',title='Detección empírica del calentamiento')
    ax.legend(fontsize=8);fig.tight_layout();fig.savefig(OUT/'01_estado_estable.png',dpi=160);plt.close(fig)
    pd.DataFrame({'tiempo':centros,'media_bloques':welch,'media_movil':suave}).to_csv(OUT/'piloto_welch.csv',index=False)
    finales=[simular(22000+i) for i in range(replicas)]
    before=[];after=[];cajeros=[];tipos=[]
    for r,d in enumerate(finales,1):
        before.append({'replica':r,**resumen(d,0,3)})
        after.append({'replica':r,**resumen(d,warm,3)})
        g=d[d.llegada>=warm]
        for k in range(1,4):
            z=g[g.cajero==k]
            cajeros.append({'replica':r,'cajero':k,'servicio':z.servicio.mean(),'espera':z.espera.mean(),'total':z.total.mean(),'usuarios':len(z)})
        for k,nombre in enumerate(TIPOS):
            tipos.append({'replica':r,'tipo':nombre,'usuarios':int((g.tipo==k).sum())})
    caj=pd.DataFrame(cajeros); tip=pd.DataFrame(tipos)
    filas=[]
    for k,z in caj.groupby('cajero'):
        row={'cajero':k}
        for campo in ['servicio','espera','total','usuarios']:
            m,h=ic(z[campo]);row[campo]=m;row[campo+'_semiancho95']=h
            row[campo+'_sd_replicas']=float(z[campo].std(ddof=1))
            row[campo+'_min_media_replica']=float(z[campo].min())
            row[campo+'_max_media_replica']=float(z[campo].max())
        filas.append(row)
    tabla_caj=pd.DataFrame(filas)
    cohortes=pd.concat([d[d.llegada>=warm].assign(replica=i+1) for i,d in enumerate(finales)],ignore_index=True)
    dispersion=cohortes.groupby('cajero')['servicio'].agg(usuarios='count',media='mean',desviacion='std',minimo='min',maximo='max').reset_index()
    tiempos_tipo=[]
    for k,nombre in enumerate(TIPOS):
        z=cohortes[cohortes.tipo==k]
        row={'tipo':nombre,'servicio_teorico':SERV[k],'usuarios':len(z)}
        for campo in ['servicio','espera','total']:
            medias=z.groupby('replica')[campo].mean()
            row[campo],row[campo+'_semiancho95']=ic(medias)
        row['servicio_sd_clientes']=float(z.servicio.std(ddof=1))
        tiempos_tipo.append(row)
    tiempos_tipo=pd.DataFrame(tiempos_tipo)
    colas=pd.DataFrame([{'replica':i+1,'cajero':k,**resumen(d[d.cajero==k],warm,1)} for i,d in enumerate(finales) for k in range(1,4)])
    colas_resumen=[]
    for k,z in colas.groupby('cajero'):
        row={'cajero':k}
        for campo in ['ocupacion','lq_total','espera','total','prob_espera_mayor5']:
            row[campo],row[campo+'_semiancho95']=ic(z[campo])
        colas_resumen.append(row)
    colas_resumen=pd.DataFrame(colas_resumen)
    tabla_tip=pd.DataFrame([{'tipo':k,'promedio':ic(z.usuarios)[0],'semiancho95':ic(z.usuarios)[1],
                            'proporcion':z.usuarios.sum()/tip.usuarios.sum()} for k,z in tip.groupby('tipo',sort=False)])
    # Escenarios: se mantiene demanda entre números de cajeros; no se supone fila única.
    escenarios=[]
    for modo in ['mm1','tipos']:
        for c in range(1,6):
            vals=[resumen(simular(33000+i,c,modo),warm,c) for i in range(replicas)]
            m,h=ic([v['espera'] for v in vals]);rho,wq=teorico(c,modo)
            extras={}
            for campo in ['total','ocupacion','lq_total','lq_por_cajero','prob_espera_mayor5']:
                extras[campo],extras[campo+'_semiancho95']=ic([v[campo] for v in vals])
            extras['p_valor_teoria_espera']=float(ttest_1samp([v['espera'] for v in vals],wq).pvalue)
            # Criterio ampliado: tiempo TOTAL <=5 min y cola media por cajero <=3.
            # Conservar el criterio original para hacer visible la consecuencia de cada umbral.
            extras['cumple_ampliado']=bool(m+h<=2 and rho<=.85 and extras['total']+extras['total_semiancho95']<=5
                                          and extras['lq_por_cajero']+extras['lq_por_cajero_semiancho95']<=3
                                          and extras['prob_espera_mayor5']+extras['prob_espera_mayor5_semiancho95']<=.10)
            escenarios.append({**extras,'modo':modo,'cajeros':c,'espera':m,'semiancho95':h,'limite_superior95':m+h,
                              'utilizacion_teorica':rho,'espera_teorica':wq,'cumple':bool(m+h<=2 and rho<=.85)})
    esc=pd.DataFrame(escenarios)
    # Sensibilidad hipotética: el reparto base 27,5/27,5 está confirmado por el laboratorio.
    sensibilidad=[]
    for lento in [.10,.275,.45]:
        p=np.array([.25,.20,lento,.55-lento]); tasa=1/float(p@INTER)
        for c in [3,4]:
            rho,wq=teorico(c,'tipos',tasa,p)
            sensibilidad.append({'porcentaje_lento':lento*100,'porcentaje_muy_lento':( .55-lento)*100,'cajeros':c,
                                  'llegadas_hora':tasa*60,'utilizacion':rho,'espera_teorica':wq})
    # Otra lectura: cuatro flujos simultáneos con las tasas de la tabla.
    # Cambia la composición: no afirmar que preserva 25/20/55.
    rates=1/INTER; tasa_alt=float(rates.sum()); p_alt=rates/tasa_alt
    for c in range(3,9):
        rho,wq=teorico(c,'tipos',tasa_alt,p_alt)
        sensibilidad.append({'porcentaje_lento':p_alt[2]*100,'porcentaje_muy_lento':p_alt[3]*100,'cajeros':c,
                              'llegadas_hora':tasa_alt*60,'utilizacion':rho,'espera_teorica':wq,'lectura':'Flujos simultáneos; porcentajes distintos'})
    # Verificación cuantitativa por contraste teórico, sin forzar ajuste de parámetros.
    ver=esc.copy();ver['error_absoluto']=abs(ver.espera-ver.espera_teorica)
    ver['teoria_en_ic95']=(abs(ver.espera-ver.espera_teorica)<=ver.semiancho95)
    # Antes/después con idénticas réplicas y una trayectoria ilustrativa.
    fig,axs=plt.subplots(1,2,figsize=(10,4))
    d=finales[0]; n=np.arange(1,len(d)+1)
    axs[0].plot(d.llegada,d.espera.cumsum()/n,label='Desde sistema vacío')
    g=d[d.llegada>=warm]
    axs[0].plot(g.llegada,g.espera.cumsum()/np.arange(1,len(g)+1),label='Solo llegadas posteriores al corte')
    axs[0].axvline(warm,color='gray',ls='--');axs[0].set(xlabel='Tiempo (min)',ylabel='Espera acumulada media (min)',title='Una réplica ilustrativa');axs[0].legend(fontsize=8)
    mb,hb=ic([x['espera'] for x in before]);ma,ha=ic([x['espera'] for x in after])
    axs[1].bar(['Antes','Después'],[mb,ma],yerr=[hb,ha],capsize=5,color=['#8695a4','#247b84'])
    axs[1].set(ylabel='Espera media e IC 95% (min)',title=f'{replicas} réplicas independientes')
    fig.tight_layout();fig.savefig(OUT/'02_antes_despues.png',dpi=160);plt.close(fig)
    fig,ax=plt.subplots(figsize=(8,4))
    for modo,z in esc.groupby('modo'):
        ax.errorbar(z.cajeros,z.espera,yerr=z.semiancho95,marker='o',capsize=3,label=modo)
    ax.axhline(2,color='red',ls='--',label='Criterio 2 minutos');ax.set(xlabel='Cajeros con filas independientes',ylabel='Espera media (min)',title='Estrategia aplicada mediante escenarios');ax.legend();fig.tight_layout();fig.savefig(OUT/'03_escenarios.png',dpi=160);plt.close(fig)
    fig,ax=plt.subplots(figsize=(8,3))
    for modo,z in ver.groupby('modo'):
        ax.plot(z.cajeros,z.espera,'o-',label=f'Simulación {modo}')
        ax.plot(z.cajeros,z.espera_teorica,'x--',label=f'Teoría {modo}')
    ax.set(xlabel='Número de cajeros',ylabel='Espera media (min)',title='Verificación frente a resultados analíticos');ax.legend();fig.tight_layout();fig.savefig(OUT/'04_verificacion.png',dpi=160);plt.close(fig)
    # Gráfica del proceso de construcción, calibración y validación.
    fig,ax=plt.subplots(figsize=(9,2.2));ax.axis('off')
    textos=['Datos y supuestos\nPorcentajes y llegadas','Verificación\nFCFS y no solapamiento','Calibración pendiente\nRequiere observaciones reales','Validación analítica\nM/M/1 y M/G/1','Calentamiento y réplicas\nWelch e intervalos','Decisión condicional\nComparar 1 a 5 cajeros']
    coords=[(.02,.78),(.36,.78),(.70,.78),(.70,.22),(.36,.22),(.02,.22)]
    for texto,(x,y) in zip(textos,coords):
        ax.text(x,y,texto,transform=ax.transAxes,fontsize=9,va='center',bbox=dict(boxstyle='round,pad=.5',fc='#eef3f5',ec='#647785'))
    for i,j in [(0,1),(1,2),(2,3),(3,4),(4,5)]:
        x,y=coords[i];xx,yy=coords[j]
        
        if abs(y-yy)<.01:
            ini=(x+.25,y) if xx>x else (x,y)
            fin=(xx-.01,yy) if xx>x else (xx+.26,yy)
        else:
            ini=(x+.12,y-.18);fin=(xx+.12,yy+.18)
        ax.annotate('',xy=fin,xytext=ini,xycoords='axes fraction',arrowprops=dict(arrowstyle='->',color='#647785'))
    fig.tight_layout();fig.savefig(OUT/'05_proceso.png',dpi=160);plt.close(fig)
    # Promedios agregados de usuarios, con IC entre réplicas.
    fig,ax=plt.subplots(figsize=(8,3.4))
    ax.bar(tabla_tip.tipo,tabla_tip.promedio,yerr=tabla_tip.semiancho95,capsize=4,color=['#399b79','#418aca','#e6a340','#bb616c'])
    ax.set(ylabel='Usuarios por réplica',title='Usuarios por tipo en los tres cajeros')
    fig.tight_layout();fig.savefig(OUT/'06_usuarios_tipo.png',dpi=160);plt.close(fig)
    fig,ax=plt.subplots(figsize=(8,3.4))
    x=np.arange(4);w=.25
    for offset,campo,label in [(-1,'servicio','Servicio'),(0,'espera','Espera'),(1,'total','Total')]:
        ax.bar(x+offset*w,tiempos_tipo[campo],w,yerr=tiempos_tipo[campo+'_semiancho95'],capsize=3,label=label)
    ax.set(xticks=x,xticklabels=TIPOS,ylabel='Media e IC 95 % (min)',title='Tiempos observados según tipo de usuario')
    ax.legend();fig.tight_layout();fig.savefig(OUT/'07_tiempos_tipo.png',dpi=160);plt.close(fig)
    fig,axs=plt.subplots(1,2,figsize=(9,3.3))
    z=esc[esc.modo=='tipos']
    axs[0].errorbar(z.cajeros,z.total,yerr=z.total_semiancho95,marker='o',capsize=3)
    axs[0].axhline(5,color='red',ls='--',label='Tiempo total máximo propuesto')
    axs[0].set(xlabel='Cajeros',ylabel='Tiempo total (min)');axs[0].legend(fontsize=7)
    axs[1].errorbar(z.cajeros,z.lq_por_cajero,yerr=z.lq_por_cajero_semiancho95,marker='o',capsize=3)
    axs[1].set(xlabel='Cajeros',ylabel='Usuarios esperando por cajero')
    fig.tight_layout();fig.savefig(OUT/'08_capacidad_y_colas.png',dpi=160);plt.close(fig)
    # Caso de control del laboratorio: solo rápidos, lambda=1/3, mu=1, un cajero.
    control=[resumen(simular(44000+i,c=1,modo='mm1',tasa=1/3,p=np.array([1.,0,0,0])),warm,1) for i in range(replicas)]
    control_tabla=[]
    for campo,teoria in [('espera',.5),('total',1.5),('ocupacion',1/3),('lq_total',1/6)]:
        media,h=ic([v[campo] for v in control])
        control_tabla.append({'metrica':campo,'teoria':teoria,'media':media,'semiancho95':h,
                              'teoria_en_ic95':bool(abs(media-teoria)<=h)})
    control_tabla=pd.DataFrame(control_tabla)
    tablas={'Cajeros':tabla_caj,'Usuarios_tipo':tabla_tip,'Escenarios':esc,'Sensibilidad':pd.DataFrame(sensibilidad),
            'Dispersion_servicio':dispersion,'Tiempos_tipo':tiempos_tipo,'Colas_cajeros':colas_resumen,
            'Replicas_colas':colas,'Control_rapidos':control_tabla,'Verificacion':ver,'Antes':pd.DataFrame(before),'Despues':pd.DataFrame(after),'Replicas_cajeros':caj,'Replicas_tipos':tip}
    with pd.ExcelWriter(OUT/'Resultados_Supercentro.xlsx',engine='openpyxl') as writer:
        for nombre,tabla in tablas.items():
            tabla.to_excel(writer,sheet_name=nombre,index=False)
            tabla.to_csv(OUT/(nombre+'.csv'),index=False)
            ws=writer.sheets[nombre];ws.freeze_panes='A2';ws.auto_filter.ref=ws.dimensions
            for col in ws.columns:
                ws.column_dimensions[col[0].column_letter].width=min(30,max(14,max(len(str(v.value)) for v in col)+2))
    finales[0].to_csv(OUT/'eventos_replica_1.csv',index=False)
    meta={'semilla_pilotos':11000,'semilla_finales':22000,'semilla_escenarios':33000,'pilotos':PILOTOS,
          'tiempo_piloto':TPILOTO,'calentamiento':warm,'replicas':replicas,'tiempo_total':HORIZONTE,
          'tiempo_util':HORIZONTE-warm,'media_servicio':MEDIA,'tasa_global_min':LAMBDA,'media_interarribo':float(P@INTER),
          'referencia_welch':referencia,'tolerancia_welch':tolerancia,'sd_pilotos':sd,'objetivo_semiancho':.1,
          'antes':[mb,hb],'despues':[ma,ha],'precision_lograda':bool(ha<=.1),
          'verificacion_fcfs':'Aprobada en todas las corridas','conteo_conservacion':'Aprobado',
          'reparto_fuente':'Laboratorio Final - Parqueaderos.html: 25/20/27.5/27.5',
          'criterio_original':'IC superior espera<=2 min; utilizacion<=0.85',
          'criterio_ampliado':'Ademas IC superior total<=5 min, Lq por cajero<=3, P(espera>5)<=0.10',
          'cajeros_recomendados_ampliado':int(esc[(esc.modo=='tipos') & esc.cumple_ampliado].cajeros.min()),
          'lectura_alternativa_tasa':tasa_alt,'lectura_alternativa_proporciones':p_alt.tolist()}
    (OUT/'configuracion_y_control.json').write_text(json.dumps(meta,indent=2,ensure_ascii=False),encoding='utf-8')
    print(json.dumps(meta,indent=2,ensure_ascii=False))
    print(tabla_caj.to_string(index=False)); print(esc.to_string(index=False))

if __name__=='__main__':
    main()
