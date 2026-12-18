# -*- coding: utf-8 -*-

from osv import osv
from tools.translate import _


from lxml import etree
from df_payroll.report import report_sxw2
from report import report_sxw

class df_payroll_report(report_sxw.rml_parse):
    title = None
    pageSize = None
    rotation = None
    leftMargin = None
    rightMargin = None
    topMargin = None
    bottomMargin = None
    widthFrame = None
    heightFrame = None
    headColumns = None
    detailColumns = None
    rules_line = []    
    rules = []    
    rml_custom_header = None
    active_report_id = None
    
    POINT_BY_INCH = 72 # One point is 1/72 of an inch
    WIDTH_CODE = 50
    WIDTH_CI = 70
    WIDTH_NAME = 180
    WIDTH_SIGN = 60
    
    payroll_id = None
    subtotalColumns = None
    totalColumns = None
    lineStyles = None
    
    department_ids = []
    lines_per_department = {}
    subtotales_per_department = {}
    totales = {}
    subtotales = {}
    globales = {'empresa': None, 'nomina':None, 'desde': None, 'hasta': None}
    
    filters = None
    payroll_rule_ids = None
    
    filtered_department_ids = None
    widthFrameInch = 10.0
    
    prefix_rule_column = 'column'
    print_sign = True
          
    def _add_header(self, rml_dom, header='external'):
        if header == 'internal':
            rml_head = self.rml_header2
        elif header == 'internal landscape':
            rml_head = self.rml_header3
        else:
            rml_head = self.rml_header
        
        result = self._add_common_header(rml_dom, rml_head)
        return result
    
    def _add_custom_header(self, cr, uid, rml_dom):        
        report_config = self.pool.get('hr.payroll.report.config')              
        report_config_obj = report_config.browse(cr, uid, self.active_report_id)
        self.rml_custom_header = report_config_obj.rml_header                        
        rml_head = self.rml_custom_header
        
        widthFramePoints = self.widthFrameInch*self.POINT_BY_INCH 
        POS_X_CENTER = int(widthFramePoints/2)
        rml_head = rml_head.replace('POS_X_CENTER',str(POS_X_CENTER))
        rml_head = rml_head.replace('WIDTH_FRAME',str(widthFramePoints))
            
        result = self._add_common_header(rml_dom, rml_head)
        return result
    
    def _add_common_header(self, rml_dom, rml_head):
        head_dom = etree.XML(rml_head)
        #change            
        frame_original = rml_dom.find("template").find("pageTemplate").find("frame")            
        #end change
        for tag in head_dom:
            found = rml_dom.find('.//' + tag.tag)
            if found is not None and len(found):
                if tag.get('position'):
                    found.append(tag)
                else :
                    found.getparent().replace(found, tag)
        #change
        rml_dom.find("template").find("pageTemplate").find("frame").addnext(frame_original)
        nextFrame = etree.Element("nextFrame", name="body")        
        rml_dom.find("story").find("para").addprevious(nextFrame)
        #end change
        return True    
    
    def _get_report_config(self, report_id):        
        #obtener los valores de configuración desde la base de datos
        #ya vienen ordenados por el orden introducido a las reglas                        
        self.cr.execute("""SELECT rsr.order, sr.id, rsr.leaded, rc.width, 
                              rc.height, rc.left_margin, rc.right_margin, 
                              rc.top_margin, rc.bottom_margin, rc.orientation, rc.payroll_id,
                              rc.payroll_report, rc.title
                        FROM 
                              hr_payroll_report_config rc, 
                              hr_payroll_report_config_salary_rule rsr, 
                              hr_salary_rule sr
                        WHERE 
                              rc.id = rsr.report_id AND sr.id = rsr.rule_id 
                              AND rc.id=""" + str(report_id) + " ORDER BY rsr.order")
        
        report = self.cr.dictfetchall()
                
        widthPage = report[0]['width']
        heightPage = report[0]['height']
        leftMargin = report[0]['left_margin']
        rightMargin = report[0]['right_margin']
        topMargin = report[0]['bottom_margin'] 
        bottomMargin = report[0]['top_margin']
        self.payroll_id = report[0]['payroll_id']
        self.print_sign = report[0]['payroll_report']
        self.title = report[0]['title']
#        orientation = 0;
#        if report[0]['orientation'] == 'landscape':           
#            orientation = 270
        
        row = """
           <td>
             <para style="HEAD_STYLE">VARIABLE</para>
           </td> """
              
        col = """
           <td>
             <para style="DETAIL_STYLE">[[ l['VARIABLE'] or '0.00']]</para>
           </td> """
        
        subtot = """
           <td>
             <para style="SUBTOTAL_STYLE">[[getSubtotal( dep['id'] ,'VARIABLE')]]</para>
           </td> """
        
        tot = """
           <td>
             <para style="TOTAL_STYLE">[[ totales['VARIABLE'] ]]</para>
           </td> """
        
        ### FALTA PERSONALISARLO A LAS REGLAS DEL CICLO DE PAGO EN CUESTION ********************************************************
        sql_rule = """SELECT DISTINCT hr_payslip_line.salary_rule_id FROM hr_payslip_line"""
        
        self.cr.execute(sql_rule)
        self.rules_line = self.cr.dictfetchall()

        #### colWidths="51.0,77.0,181.0,157.0,154.0,116.0"
        headColumns = """
        <blockTable colWidths="VAR_colWidths,WIDTH_SIGN" style="tHeader">             
         <tr>
          <td>
            <para style="HEAD_STYLE">Código</para>
          </td>
          <td>
            <para style="HEAD_STYLE">C.Identidad</para>
          </td>
          <td>
            <para style="HEAD_STYLE">Nombres y apellidos</para>
          </td>"""
        
        ### colWidths="51.0,77.0,180.0,157.0,154.0,116.0"
        detailColumns = """
        <blockTable colWidths="VAR_colWidths,WIDTH_SIGN" style="tDetalle">
         <tr>
           <td>
             <para style="DETAIL_STYLE">[[ l['employee_code'] ]]</para>
           </td>
           <td>
             <para style="DETAIL_STYLE">[[l['employee_ci'] ]]</para>
           </td>
           <td>
             <para style="DETAIL_STYLE">[[ l['employee_name'] ]]</para>
           </td>"""
           
        subtotalColumns = """
        <blockTable colWidths="SUB_colWidths,WIDTH_SIGN" style="tSubtotales">
         <tr>
           <td>
             <para style="P5">Subtotales</para>
           </td>"""
           
        totalColumns = """
        <blockTable colWidths="SUB_colWidths,WIDTH_SIGN" style="tTotales">
         <tr>
           <td>
             <para style="TOTAL_STYLE">TOTAL GENERAL</para>
           </td>"""
           
        lineStyle = '<lineStyle kind="LINEABOVE" colorName="#000000" start="vNUM,0" stop="vNUM,0"/>\n'
        lineStyles = ''
        
        VAR_colWidths = str(self.WIDTH_CODE)+","+ str(self.WIDTH_CI)+","+str(self.WIDTH_NAME) 
        #"50,90,200" # Width of the columns: code, identification and name
        SUB_colWidths = str(self.WIDTH_CODE + self.WIDTH_CI + self.WIDTH_NAME)
        
        df_payroll_report.rules = []
        widthFrame = widthPage - (leftMargin + rightMargin) # pageSizeWidth - (leftMargin + RightMargin)
        self.widthFrameInch = widthFrame
        
        nRules = 0
        for rule in report:
            if {'salary_rule_id': rule['id']} in self.rules_line:
                nRules += 1
                
                VAR_colWidths += ",ONE_RULE"
                SUB_colWidths += ",ONE_RULE"
                
                rule_column_name = self._get_rule_column_name(rule['id'])#'column' + str(rule['id']))
                
                df_payroll_report.rules.append(rule['id'])            
                row_td = row.replace("VARIABLE", rule['leaded'])
                col_td = col.replace("VARIABLE", rule_column_name)
                sub_td = subtot.replace("VARIABLE", rule_column_name)
                tot_td = tot.replace("VARIABLE", rule_column_name)
                
                headColumns += row_td    
                detailColumns += col_td
                subtotalColumns += sub_td
                totalColumns += tot_td
                
                lineStyles += lineStyle.replace("vNUM", str(nRules))
        
        lineStyles += lineStyle.replace("vNUM", str(nRules+1))
        
        widthFrame_inPoints = widthFrame*self.POINT_BY_INCH
        width_fix_columns = self.WIDTH_CODE + self.WIDTH_CI + self.WIDTH_NAME
        width_var_columns = widthFrame_inPoints - width_fix_columns 
        
        if self.print_sign:
            width_var_columns = width_var_columns - self.WIDTH_SIGN
        
        widthOneRule = 0
        if nRules >0:
            widthOneRule = int(width_var_columns/nRules)
            
            VAR_colWidths = VAR_colWidths.replace("ONE_RULE", str(widthOneRule))
            SUB_colWidths = SUB_colWidths.replace("ONE_RULE", str(widthOneRule))
        
        if self.print_sign:
            # Guaranteeing to fill the whole width of the frame  
            width_sign =  widthFrame_inPoints - width_fix_columns - widthOneRule*nRules
            
            headColumns += """
              <td>
                <para style="HEAD_STYLE">FIRMA</para>
              </td>"""
        
            detailColumns += """   
                <td>
                 <para style="DETAIL_STYLE">____________</para>
                </td>"""
            
            subtotalColumns += """   
                <td>
                 <para style="SUBTOTAL_STYLE"></para>
                </td>"""
            
            totalColumns += """   
                <td>
                 <para style="TOTAL_STYLE"></para>
                </td>"""
            headColumns = headColumns.replace("WIDTH_SIGN",str(width_sign))
            detailColumns = detailColumns.replace("WIDTH_SIGN",str(width_sign))
            subtotalColumns = subtotalColumns.replace("WIDTH_SIGN",str(width_sign))
            totalColumns = totalColumns.replace("WIDTH_SIGN",str(width_sign))
        else:
            headColumns = headColumns.replace(",WIDTH_SIGN","")
            detailColumns = detailColumns.replace(",WIDTH_SIGN","")
            subtotalColumns = subtotalColumns.replace(",WIDTH_SIGN","")
            totalColumns = totalColumns.replace(",WIDTH_SIGN","")
        
        headColumns += """
            </tr>      
          </blockTable>"""
        
        detailColumns += """   
          </tr>
        </blockTable>"""
        
        subtotalColumns += """   
          </tr>
        </blockTable>"""
        
        totalColumns += """   
          </tr>
        </blockTable>"""
        
        headColumns = headColumns.replace("VAR_colWidths",VAR_colWidths)
#        headColumns = headColumns.replace("HEAD_STYLE","P10")
        
        detailColumns = detailColumns.replace("VAR_colWidths",VAR_colWidths)
#        detailColumns = detailColumns.replace("DETAIL_STYLE","P14")
        
        subtotalColumns = subtotalColumns.replace("SUB_colWidths",SUB_colWidths)
#        subtotalColumns = subtotalColumns.replace("SUBTOTAL_STYLE","P12")
        
        totalColumns = totalColumns.replace("SUB_colWidths",SUB_colWidths)
#        totalColumns = totalColumns.replace("TOTAL_STYLE","P12")
                      
        #widthFrame = widthPage - (leftMargin + rightMargin) # pageSizeWidth - (leftMargin + RightMargin)
        heightFrame = heightPage - (topMargin + bottomMargin) # pageSizeHeight - (topMargin + bottomMargin)
                        
        self.pageSize = [('\[\[pageSize\]\]', '(' + str(widthPage) + 'in,' + str(heightPage) + 'in)')]
#        self.rotation = [('\[\[rotation\]\]', str(orientation))]
        self.leftMargin = [('\[\[leftMargin\]\]', str(leftMargin) + 'in')]
        self.rightMargin = [('\[\[rightMargin\]\]', str(rightMargin) + 'in')] 
        self.topMargin = [('\[\[topMargin\]\]', str(topMargin) + 'in')]
        self.bottomMargin = [('\[\[bottomMargin\]\]', str(bottomMargin) + 'in')]               
        self.widthFrame = [('\[\[widthFrame\]\]', str(widthFrame) + 'in')]
        self.heightFrame = [('\[\[heightFrame\]\]', str(heightFrame) + 'in')]
        
        self.headColumns = [('\[\[headColumns\]\]', headColumns)]
        self.detailColumns = [('\[\[detailColumns\]\]', detailColumns)]
        
        self.subtotalColumns = [('\[\[subtotalColumns\]\]', subtotalColumns)]
        self.totalColumns = [('\[\[totalColumns\]\]', totalColumns)]
        
        self.lineStyles = [('\[\[lineStyles\]\]', lineStyles)] 
        
        # The lasts variables are in the form [('\[\[VARIABLE\]\]', VARIABLE)]
        # because they are replaced in the parser class "report_sxw2", before the 
        # report was rendered.
    
    def _update_filters(self,cr, uid, report_id, context=None):
        
        if report_id:
            self.filters = None
            self.filtered_department_ids = None
            report_config = self.pool.get('hr.payroll.report.config')
            
            report_config_obj = report_config.browse(cr, uid, report_id, context=context)
            
            if report_config_obj.filter_ids:
                self.filters = report_config_obj.filter_ids
            
            if report_config_obj.departments_ids:
                self.filtered_department_ids = []
                for dep in report_config_obj.departments_ids:
                    self.filtered_department_ids.append(dep.id)
            
            return True
        return False
    
    def _update_payroll_rule_ids(self, cr, uid, payroll_id, context):
        
        if payroll_id:
            payroll = self.pool.get('hr.payroll').browse(cr, uid, payroll_id, context=context)
            
            if not payroll:
                return False
            
            self.payroll_rule_ids = None
            lista = []
            
            for rule in payroll.rule_ids:
                lista.append(rule.id)
                
            if lista:
                self.payroll_rule_ids = lista
            return True
        
        return False 

    def __init__(self, cr, uid, name, context):
        super(df_payroll_report, self).__init__(cr, uid, name, context)
                       
        report_config = self.pool.get('hr.payroll.report.config')
        self.filters = None
        self.filtered_department_ids = None
        
        if context.has_key('reference'):
            self.active_report_id = context['reference']                  
            self._get_report_config(self.active_report_id)                        
            self.localcontext.update({'detailColumns': self.detailColumns,})
            run_id = context.get('payslip_run_id',None)
            self._update_filters(cr, uid, self.active_report_id, context)
            self._update_payroll_rule_ids(cr, uid, self.payroll_id, context)
            self._get_payslip_line(run_id)
            self._update_sign_users(run_id)
        else:   
            self.active_report_id = context['active_id']
            self._get_report_config(self.active_report_id)                        
                                                                        
        report_config_obj = report_config.browse(cr, uid, self.active_report_id)                              
        self.localcontext['report'] = report_config_obj
        
        self.localcontext.update({
            'pageSize': self.pageSize,
#            'rotation': self.rotation,
            'leftMargin': self.leftMargin,
            'rightMargin': self.rightMargin,
            'topMargin': self.topMargin,
            'bottomMargin': self.bottomMargin,
            'widthFrame': self.widthFrame,
            'heightFrame': self.heightFrame,
            'headColumns': self.headColumns,
        })
        
        fixHeadTables = self._fixHeadTables.get(str(report_config_obj.orientation),"")
        
        self.localcontext.update({
            'get_departments': self._get_departments,
            'get_department_lines': self._get_department_lines,
            'subtotalColumns': self.subtotalColumns,
            'totalColumns': self.totalColumns,
            'getSubtotal': self._getSubtotal,
            'totales': self.totales,
            'lineStyles': self.lineStyles,
            'fixHeadTables': [('\[\[fixHeadTables\]\]', fixHeadTables)],
        })
        
        self.localcontext.update(self.globales)
        
    def _update_sign_users(self, run_id):
        
        sign_params = {
            'confeccionado_por': False, 'revisado_por': False, 'aprobado_por': False,
        }
        
        where = ";"
        if run_id:
            where = " WHERE pr.id = %s;"%(run_id)
        else:
            where = " WHERE pr.payroll_id = %s order by id desc limit 1;"%(self.payroll_id)
            
        run_id_sql = "SELECT pr.id, pr.confeccionado_por_id, emp1.full_name AS confeccionado_por,\
                             pr.revisado_por_id, emp2.full_name AS revisado_por,\
                             pr.aprobado_por_id, emp3.full_name AS aprobado_por\
                      FROM hr_payslip_run pr INNER JOIN hr_employee emp1 ON emp1.id = pr.confeccionado_por_id\
                           INNER JOIN hr_employee emp2 ON emp2.id = pr.revisado_por_id\
                           INNER JOIN hr_employee emp3 ON emp3.id = pr.aprobado_por_id\
                      %s"%(where)
        
        self.cr.execute(run_id_sql)
        res = self.cr.dictfetchone()
        if res:
            sign_params['confeccionado_por'] = res['confeccionado_por']
            sign_params['revisado_por'] = res['revisado_por']
            sign_params['aprobado_por'] = res['aprobado_por']
                
        self.localcontext.update(sign_params)
    
    def _get_departments(self, objects):
        result = []
         
        if self.department_ids:
            where = ''
            for id in self.department_ids:
                where += '%s'%(id) + ','
            where = where[0:-1]
             
            self.cr.execute('''SELECT id,name from hr_department where id in (%s) '''%where)
            for row in self.cr.fetchall():
                dict = {'id': row[0], 'name': row[1]}
                result += [dict]
    
        return result

    def _getSubtotal(self,dep,column):
        if not (dep and column) :
            return None
        return self.subtotales[dep][column]
    
    def _get_department_lines(self, objects):
        
        if not (objects and self.lines_per_departmen):
            return []
        
        return self.lines_per_departmen[objects['id']]
    
    def _get_payslip_line (self,run_id):                                                    
        
        select,list_columns = self._active_crosstab(run_id)
        
        # The result of the crosstab is stored on "crosstab_hr_payslip_line" table
        self.cr.execute('DROP TABLE IF EXISTS crosstab_hr_payslip_line CASCADE;')
        
        self.cr.execute(select)
        result = self.cr.dictfetchall()
        
        # The result of the crosstab is stored on "crosstab_hr_payslip_line" table
        if not result:
            return []
        
        sql_result = 'SELECT * FROM crosstab_hr_payslip_line;'
        self.cr.execute(sql_result)
        result = self.cr.dictfetchall()
        
        l = {}
        self.totales = {}
        self.subtotales = {}
        dep_ids = []
        for row in result:
            fila_visible = True
            if self.filters:
                for filter in self.filters:
                    rule_one = self._get_rule_column_name(filter.rule_one.id)
                    rule_two = self._get_rule_column_name(filter.rule_two.id)
                    
                    if not (row.has_key(rule_one) and row.has_key(rule_two)):
                        continue
                    expr = "%s %s %s"%(rule_one, filter.operator, rule_two)
                    fila_visible = eval(expr, row)
            
            if not fila_visible:
                continue
            
            dep = row['department_id']
            if dep not in dep_ids:
                dep_ids += [dep]
            
            lista = l.get(dep, [])
            lista = lista + [row]
            l[dep] = lista
            
            for column in list_columns:
                vTotal = self.totales.get(column,0.0)
                value = row.get(column,0.0)
                if not value:
                    value = 0.0
                vTotal += value
                
                self.totales[column] = vTotal
                
                vSubtotDep = self.subtotales.get(dep,{})
                vSubtot = vSubtotDep.get(column,0.0)
                vSubtot += value
                
                vSubtotDep[column] = vSubtot
                self.subtotales[dep] = vSubtotDep
        
        self.lines_per_departmen = l
        self.department_ids = dep_ids
        
        return result
    
    def _get_prefix_rule_column(self):
        return self.prefix_rule_column
    
    def _get_rule_column_name(self, rule_id):
        if not rule_id:
            return False
        
        return '%s%s'%(self._get_prefix_rule_column(), rule_id)
    
    def _active_crosstab(self,pRun_id):
        
        self.cr.execute("""SELECT p.id,p.name,c.name as company from hr_payroll p inner join res_company c 
                            on p.company_id = c.id where p.id = %s"""%(self.payroll_id))
        
        res = self.cr.dictfetchall()
        if res:
            self.globales['empresa'] = res[0]['company']
            self.globales['nomina'] = res[0]['name'] if not self.title else self.title
        
        run_id_sql = "SELECT id,date_start,date_end from hr_payslip_run pr"
        if pRun_id:
            run_id_sql = "SELECT id,date_start,date_end from hr_payslip_run pr where pr.id = %s"%(pRun_id)
        else:
            run_id_sql = "SELECT id,date_start,date_end from hr_payslip_run pr where pr.payroll_id = %s order by id desc limit 1"%(self.payroll_id)
        
        run_id = -1
        self.cr.execute(run_id_sql)
        res = self.cr.dictfetchall()
        if res:
            run_id = res[0]['id']
            
            fecha = res[0]['date_start']
            self.globales['desde'] = '%s/%s/%s'%(fecha[8:],fecha[5:7],fecha[:4])
            
            fecha = res[0]['date_end']
            self.globales['hasta'] = '%s/%s/%s'%(fecha[8:],fecha[5:7],fecha[:4])
            
        filterStr = ""
        if self.filtered_department_ids:
            for dep_id in self.filtered_department_ids:
                filterStr += str(dep_id)+","
            filterStr = filterStr[:-1]
                
            filterStr = "AND department_id in (%s)"%filterStr
        
        rule_ids = df_payroll_report.rules
        if self.payroll_rule_ids:
            rule_ids = self.payroll_rule_ids
            
        list_columns = []
        strIn = ""
        
        for rule in rule_ids:
            if {'salary_rule_id': rule} in self.rules_line:
                strIn = strIn + '%s,'%(rule)
                columnName = self._get_rule_column_name(rule)#'column' + str(rule)
                list_columns += [columnName]
        strIn = strIn[:-1]
        
        sql = """SELECT payroll_crosstab('hr_payslip_line','salary_rule_id','employee_code','amount','sum',
        'SELECT DISTINCT salary_rule_id FROM hr_payslip_line WHERE salary_rule_id in (%s)','column',
        'slip_id in (SELECT id FROM hr_payslip WHERE payslip_run_id = %s) %s','','employee_ci, employee_name, department_id',
        'employee_ci varchar(11), employee_name varchar(50), department_id numeric');"""%(strIn, run_id, filterStr)
        
        return sql,list_columns
    
    def _active_crosstab_OLD(self,pRun_id):
        
        print self._active_crosstab2(pRun_id)
        
        self.cr.execute("""SELECT p.id,p.name,c.name as company from hr_payroll p inner join res_company c 
                            on p.company_id = c.id where p.id = %s"""%(self.payroll_id))
        
        res = self.cr.dictfetchall()
        if res:
            self.globales['empresa'] = res[0]['company']
            self.globales['nomina'] = res[0]['name']
        
        run_id_sql = "SELECT id,date_start,date_end from hr_payslip_run pr"
        if pRun_id:
            run_id_sql = "SELECT id,date_start,date_end from hr_payslip_run pr where pr.id = %s"%(pRun_id)
        else:
            run_id_sql = "SELECT id,date_start,date_end from hr_payslip_run pr where pr.payroll_id = %s order by id desc limit 1"%(self.payroll_id)
        
        run_id = -1
        self.cr.execute(run_id_sql)
        res = self.cr.dictfetchall()
        if res:
            run_id = res[0]['id']
            
            fecha = res[0]['date_start']
            self.globales['desde'] = '%s/%s/%s'%(fecha[8:],fecha[5:7],fecha[:4])
            
            fecha = res[0]['date_end']
            self.globales['hasta'] = '%s/%s/%s'%(fecha[8:],fecha[5:7],fecha[:4])
            
        andStr = ""
        filterStr = ""
        if self.filtered_department_ids:
            for dep_id in self.filtered_department_ids:
                andStr += str(dep_id)+","
            andStr = andStr[:-1]
                
            andStr = " AND pl.department_id in (%s)"%andStr
            filterStr = "department_id in (%s)"%andStr
        
        sql = """SELECT * FROM crosstab('SELECT pl.employee_code, pl.employee_ci, pl.employee_name,pl.department_id,
                        pl.salary_rule_id, pl.total_on_payslip
                   FROM hr_payslip, hr_payslip_line pl
                  WHERE hr_payslip.id = pl.slip_id AND hr_payslip.payslip_run_id = %s %s
               GROUP BY pl.employee_code, pl.employee_ci, pl.employee_name,pl.department_id, pl.salary_rule_id, pl.total_on_payslip
               ORDER BY 1', 'SELECT DISTINCT salary_rule_id FROM hr_payslip_line"""%(run_id, andStr)
        
        where_str = " WHERE "
        columns_str = "employee_code varchar(15), employee_ci varchar(11), employee_name varchar(50), employee_depart numeric, "
        
        list_columns = []
        #agregar las reglas seleccionadas en la configuración del reporte
        columns_str_copy = ''
        
        rule_ids = df_payroll_report.rules
        if self.payroll_rule_ids:
            rule_ids = self.payroll_rule_ids
        
        for rule in rule_ids:
            if {'salary_rule_id': rule} in self.rules_line:
                columnName = self._get_rule_column_name(rule)#'column' + str(rule)            
                where_str += "salary_rule_id = " + str(rule) + " OR "
                columns_str_copy += columnName + " numeric, "
                list_columns += [columnName]
                        
        where_str = where_str[:-4]
        
        # Now we must execute the query to know the real order of the rules id from result of the crosstab 
        distinct_rule_id_query = "SELECT DISTINCT salary_rule_id FROM hr_payslip_line" + where_str        
        self.cr.execute(distinct_rule_id_query)
        res = self.cr.dictfetchall()
        if res:
            for row in res:
                #columns_str += 'column' + str(row['salary_rule_id']) + " numeric, "
                columns_str += self._get_rule_column_name(row['salary_rule_id']) + " numeric, "
        else:
            columns_str += columns_str_copy
                
        columns_str = columns_str[:-2]
        
        sql = sql + where_str + "') AS ct(" + columns_str + ")"
        print sql
        return sql, list_columns
    
    _fixHeadTables = {
                'portrait': """
    <blockTable colWidths="56.0,155.0,345.0" style="tEmpresa">
      <tr>
        <td>
          <para style="P19">Empresa:</para>
        </td>
        <td>
          <para style="P13">[[empresa]]</para>
        </td>
        <td>
          <para style="P15">[[nomina]]</para>
        </td>
      </tr>
    </blockTable>
    <blockTable colWidths="211.0,122.0,98.0,76.0,49.0" style="tPeriodoPago">
      <tr>
        <td>
          <para style="P1">Período de Pago</para>
        </td>
        <td>
          <para style="P7">
            <font color="white"> </font>
          </para>
        </td>
        <td>
          <para style="P6">
            <font color="white"> </font>
          </para>
        </td>
        <td>
          <para style="P9">Código:</para>
        </td>
        <td>
          <para style="P7">_________</para>
        </td>
      </tr>
    </blockTable>
    <blockTable colWidths="43.0,63.0,50.0,55.0,122.0,98.0,75.0,50.0" style="tPeriodoPago">
      <tr>
        <td>
          <para style="P9">Desde: </para>
        </td>
        <td>
          <para style="P8">[[desde]]</para>
        </td>
        <td>
          <para style="P9">Hasta: </para>
        </td>
        <td>
          <para style="P8">[[hasta]]</para>
        </td>
        <td>
          <para style="P9">Nro de Cheque:</para>
        </td>
        <td>
          <para style="P7">__________</para>
        </td>
        <td>
          <para style="P9">Nómina No: </para>
        </td>
        <td>
          <para style="P7">_________</para>
        </td>
      </tr>
    </blockTable>
    <blockTable colWidths="110.0,181.0,88.0,177.0" style="tFirmas">
      <tr>
        <td>
          <para style="P9">Confeccionado por:</para>
        </td>
        <td>
          <para style="P7">[[confeccionado_por if confeccionado_por else '___________________________________']]</para>
        </td>
        <td>
          <para style="P9">Revisado por:</para>
        </td>
        <td>
          <para style="P7">[[revisado_por if revisado_por else '__________________________________']]</para>
        </td>
      </tr>
      <tr>
        <td>
          <para style="P9">Aprobado por:</para>
        </td>
        <td>
          <para style="P7">[[aprobado_por if aprobado_por else '___________________________________']]</para>
        </td>
        <td>
          <para style="P9">Pagado por:</para>
        </td>
        <td>
          <para style="P7">__________________________________</para>
        </td>
      </tr>
    </blockTable>""",
                'landscape': """
    <blockTable colWidths="52.0,226.0,303.0,91.0,62.0" style="tEmpresa">
      <tr>
        <td>
          <para style="P19">Empresa:</para>
        </td>
        <td>
          <para style="P13">[[empresa]]</para>
        </td>
        <td>
          <para style="P15">[[nomina]]</para>
        </td>
        <td>
          <para style="P9">Código:</para>
        </td>
        <td>
          <para style="P7">__________</para>
        </td>
      </tr>
    </blockTable>
    <blockTable colWidths="110.0,46.0,76.0,47.0,102.0,135.0,67.0,90.0,63.0" style="tPeriodoPago">
      <tr>
        <td>
          <para style="P8">Período de Pago</para>
        </td>
        <td>
          <para style="P9">Desde: </para>
        </td>
        <td>
          <para style="P8">[[desde]]</para>
        </td>
        <td>
          <para style="P9">Hasta: </para>
        </td>
        <td>
          <para style="P8">[[hasta]]</para>
        </td>
        <td>
          <para style="P9">Nro de Cheque:</para>
        </td>
        <td>
          <para style="P7">__________</para>
        </td>
        <td>
          <para style="P9">Nómina No: </para>
        </td>
        <td>
          <para style="P8">__________</para>
        </td>
      </tr>
    </blockTable>
    <para style="P4">
      <font color="white"> </font>
    </para>
    <blockTable colWidths="110.0,222.0,128.0,276.0" style="tFirmas">
      <tr>
        <td>
          <para style="P9">Confeccionado por:</para>
        </td>
        <td>
          <para style="P7">[[confeccionado_por if confeccionado_por else '_______________________________________']]</para>
        </td>
        <td>
          <para style="P9">Revisado por:</para>
        </td>
        <td>
          <para style="P7">[[revisado_por if revisado_por else '_______________________________________']]</para>
        </td>
      </tr>
      <tr>
        <td>
          <para style="P9">Aprobado por:</para>
        </td>
        <td>
          <para style="P7">[[aprobado_por if aprobado_por else '_______________________________________']]</para>
        </td>
        <td>
          <para style="P9">Pagado por:</para>
        </td>
        <td>
          <para style="P7">_______________________________________</para>
        </td>
      </tr>
    </blockTable>"""
                }

#report_sxw2.report_sxw2('report.REPORTE EBB', 'hr.payslip.line', 'addons/df_payroll/report/df_payroll_report.rml', parser=df_payroll_report)
class df_payroll_report_wizard(osv.osv_memory):
        
    _name = 'df.payroll.report.wizard'
    _inherit = 'df.payroll.report.wizard'

    def print_report(self, cr, uid, ids, context=None):
        
        if context is None:
            context = {}
        
        report_id = context.get('reference', None)
        if report_id is None:
            return {}
            
        cr.execute("""SELECT rsr.order, sr.id, rsr.leaded, rc.width, 
                              rc.height, rc.left_margin, rc.right_margin, 
                              rc.top_margin, rc.bottom_margin, rc.orientation, rc.name, 
                              rc.payroll_id, p.name as payroll_name
                        FROM 
                              hr_payroll_report_config rc, 
                              hr_payroll_report_config_salary_rule rsr, 
                              hr_salary_rule sr,
                              hr_payroll p
                        WHERE 
                              rc.id = rsr.report_id AND sr.id = rsr.rule_id
                              AND rc.payroll_id = p.id
                              AND rc.id=""" + str(report_id) + " ORDER BY rsr.order")
        res_query = cr.dictfetchone()
        if not res_query:
            return {                    
                'type': 'ir.actions.act_window',
                'name': _('Report definition error!'),
                'view_mode': 'form',
                'res_model' : 'df.payroll.report.definition.error.message',
                'view_type' : 'form',
                'target' : 'new',
                'width':'30'
                }
            
        ################### 
        cr.execute("SELECT id,date_start,date_end from hr_payslip_run pr where pr.state='close' AND pr.payroll_id = %s order by id desc limit 1"%(res_query['payroll_id']))
        
        if not cr.dictfetchone():
            raise osv.except_osv(_('Error.'), _("There is no closed payslip run for '%s' payroll!")%(res_query['payroll_name']))
          
        res = self.read(cr, uid, ids, [], context=context)
        res = res and res[0] or {}
        data = {}                
        data['form'] = res
        
        str_name = _('%s report') 
        report_name = 'report.'+str_name%res_query['name']
        name = str_name%res_query['name']
        
        if not report_sxw2.report_sxw2._services.has_key(report_name):
            report_sxw2.report_sxw2(report_name, 'hr.payslip.line', 'addons/df_payroll/report/df_payroll_report.rml', parser=df_payroll_report)                 
        
        return {
            'type': 'ir.actions.report.xml',
            'report_name': name,
            'datas': data,
    }
        
df_payroll_report_wizard()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
