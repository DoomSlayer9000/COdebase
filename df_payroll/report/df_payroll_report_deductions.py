#-*- coding:utf-8 -*-

import time
from report import report_sxw

class report_example(report_sxw.rml_parse):
    sexo = False
    def __init__(self, cr, uid, name, context):
        super(report_example, self).__init__(cr, uid, name, context)
        
        self.mi_metodo()
        
        if context is None:
            context = {}
                    
        parametro = 'NO SE PASARON PARAMETROS AL REPORTE'
        parametro_wizard = context.get('parametro_wizard',False)# retorna 'False' cuando la llave 'parametro_wizard' no está en el diccionario context
        
        if parametro_wizard:
            parametro = parametro_wizard
            
        parametro_sexo = context.get('sexo',False)
        
        if parametro_sexo:
            self.sexo = parametro_sexo 
        
        self.localcontext.update({
            'parametro': parametro,
            'get_personas': self._get_personas,
        })
        
    def _get_personas(self, obj):
        
        result = obj
        
        if self.sexo:
            filtro = [('sex', '=', self.sexo),]
            personas_ids = self.pool.get('my.module.person').search(self.cr, self.uid, filtro)
            result = self.pool.get('my.module.person').browse(self.cr, self.uid, personas_ids)
        
        return result
        
    def mi_metodo(self):
        
        ##
        ##   EJECUCION DE LO QUE YO QUIERA.
        ##   CONSULTA A BD, ACCESO A OTROS
        ##   MODELOS, ETC...
        
        self.localcontext.update({
            'time': time,
            'autor': "M.Sc. Eduardo Barea Bermudez",
        })

report_sxw.report_sxw('report.my.module.person', 'my.module.person',
                       'addons\curso_c\report\report_example.rml',
                       parser=report_example)
