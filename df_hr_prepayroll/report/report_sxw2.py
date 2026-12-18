# -*- coding: utf-8 -*-

from openerp.report import render
from lxml import etree
import base64
from report import report_sxw

class report_sxw2(report_sxw.report_sxw):    
        
    def create_single_pdf(self, cr, uid, ids, data, report_xml, context=None):
        
        """
             Overwrite the function to generate the PDF.
        """
        
        if not context:
            context = {}
        logo = None
        context = context.copy()
        title = report_xml.name
        rml = report_xml.report_rml_content

        if not rml:
            return False
        rml_parser = self.parser(cr, uid, self.name2, context=context)
        objs = self.getObjects(cr, uid, ids, context)
        rml_parser.set_context(objs, data, ids, report_xml.report_type)
        processed_rml = etree.XML(rml)
        processed_rml = self.preprocess_rml(processed_rml, report_xml.report_type)
        if rml_parser.logo:
            logo = base64.decodestring(rml_parser.logo)
        create_doc = self.generators[report_xml.report_type]
        pdf = create_doc(etree.tostring(processed_rml), rml_parser.localcontext, logo, title.encode('utf8'))
        return (pdf, report_xml.report_type)
    
    def create_pdf(self, rml, localcontext = None, logo=None, title=None):
        """
             Overwrite the function to create pdf with the objective to insert in the creation of the rml
             the labels headColumns, detailColumns, subtotalColumns, totalColumns, lineStyles 
        """
        if not localcontext:
            localcontext={}
        localcontext.update({'internal_header':self.internal_header})
        if logo:
            self.bin_datas['logo'] = logo
        else:
            if 'logo' in self.bin_datas:
                del self.bin_datas['logo']
        #change           
        if "headColumns" in localcontext:
            rml = self._modify_rml_by_regexs(rml, localcontext["headColumns"])    
        if "detailColumns" in localcontext:
            rml = self._modify_rml_by_regexs(rml, localcontext["detailColumns"])
        if "subtotalColumns" in localcontext:
            rml = self._modify_rml_by_regexs(rml, localcontext["subtotalColumns"])
        if "totalColumns" in localcontext:
            rml = self._modify_rml_by_regexs(rml, localcontext["totalColumns"])
        if "lineStyles" in localcontext:
            rml = self._modify_rml_by_regexs(rml, localcontext["lineStyles"]) 
        #change end        
        obj = render.rml(rml, localcontext, self.bin_datas, self._get_path(), title)
        obj.render()
        return obj.get()

    def _modify_rml_by_regexs(self, rml, regexs_application_table):         
        import re
        _rml = rml
        for pattern, repl in regexs_application_table:
            _rml = re.sub(pattern, repl, _rml)                                     
        return _rml
