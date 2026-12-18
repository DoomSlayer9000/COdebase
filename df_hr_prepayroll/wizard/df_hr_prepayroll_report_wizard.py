# -*- coding: utf-8 -*-

from osv import osv
from tools.translate import _
from lxml import etree
from df_hr_prepayroll import report
from report import report_sxw
from mako.runtime import _inherit_from
from openerp.osv.fields import datetime
import time
from datetime import datetime, date, timedelta

class df_hr_prepayroll_report_columns(report_sxw.rml_parse):
    """
        Solution of Desoft to create and model the report of the prepayroll 
        as of the configuration of the same introduced for the user.
    """
    title = None
   
    headColumns = None
    detailColumns = None
    subtotalColumns = None
    totalColumns = None
    
    rml_custom_header = None
    active_report_id = None
    
    WIDTH_CODE = 32
    WIDTH_CI = 74
    WIDTH_NAME = 136
    WIDTH_CC = 74   
    
    department_ids = []
    subtotales = {}
    totales = {}
     
    prepayroll_id = None
    lineStyles = None
    
    prepayroll_reason_ids = None
    
    prefix_reason_column = 'column'   
        
    def _get_report_config(self,cr,uid,report_id): 
        """
            It obtains the configuration introduced previously for the user from 
            the base of data and it model the planlet bases of the report.
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later. 
            :param report_id: Id of the report.
            
        """
        self.cr.execute("""SELECT rsr.order, sr.id, rsr.leaded,rc.prepayroll_id
                            FROM 
                              public.df_hr_prepayroll_report_config rc, 
                              public.ir_model_fields sr, 
                              public.df_hr_prepayroll_crosstab rsr
                            WHERE 
                              rc.id = rsr.report_id AND sr.id = rsr.reason_id 
                              AND rc.id=""" + str(report_id) + " ORDER BY rsr.order")
        
        report = self.cr.dictfetchall()
                      
        self.prepayroll_id = report[0]['prepayroll_id'] 
            
        row = """
           <td>
             <para style="HEAD_STYLE">VARIABLE</para>
           </td> """ 
           
        col = """
           <td>
             <para style="DETAIL_STYLE"> [[ v['VARIABLE'] ]] </para>
           </td> """
           
        subtot = """
           <td>
             <para style="SUBTOTAL_STYLE">[[getSubtotal( dep['id'] ,'VARIABLE')]]</para>
           </td> """
       
        tot = """
           <td>
             <para style="TOTAL_STYLE">[[ totales['VARIABLE'] ]]</para>
           </td> """  
        
        headColumns = """
        <blockTable colWidths="VAR_colWidths" style="Tabla1">             
         <tr>
          <td>
            <para style="HEAD_STYLE">Cód</para>
          </td>
          <td>
            <para style="HEAD_STYLE">CI</para>
          </td>
          <td>
            <para style="HEAD_STYLE">Nombre y Apellidos<font face="Helvetica">(</font>Categ. Ocup.<font face="Helvetica">)</font></para>
          </td>          
          """
          
        detailColumns = """
        <blockTable colWidths="VAR_colWidths" style="Tabla2">
         <tr>
           <td>
             <para style="DETAIL_STYLE"> [[ v['code'] ]] </para>
           </td>
           <td>
             <para style="DETAIL_STYLE"> [[ v['ci'] ]] </para>             
           </td>
           <td>
             <para style="DETAIL_STYLE"> [[ v['name'] ]] </para>
             <para style="P7"><font face="Helvetica">(</font>[[ v['cat_ocp'] ]]<font face="Helvetica">)</font></para>             
           </td>           
           """
        
        subtotalColumns = """
        <blockTable colWidths="SUB_colWidths" style="tSubtotales">
         <tr>
           <td>
             <para style="P14">Subtotales</para>
           </td>"""
        
        totalColumns = """
        <blockTable colWidths="SUB_colWidths" style="tTotales">
         <tr>
           <td>
             <para style="P14">TOTAL GENERAL</para>
           </td>"""
        
        lineStyle = '<lineStyle kind="LINEABOVE" colorName="#000000" start="vNUM,0" stop="vNUM,0"/>\n'
        lineStyles = ''
        
        VAR_colWidths = str(self.WIDTH_CODE)+","+ str(self.WIDTH_CI)+","+str(self.WIDTH_NAME) 
        SUB_colWidths = str(self.WIDTH_CODE + self.WIDTH_CI + self.WIDTH_NAME)
        
        df_hr_prepayroll_report_columns.reason = []
        
        nReason = 0
        for reason in report:            
                nReason += 1
                
                VAR_colWidths += ",ONE_REASON"
                SUB_colWidths += ",ONE_REASON"
                
                reason_column_name = self._get_reason_column_name(reason['id'])
                
                df_hr_prepayroll_report_columns.reason.append(reason['id'])            
                row_td = row.replace("VARIABLE", reason['leaded'])
                col_td = col.replace("VARIABLE", reason_column_name)
                sub_td = subtot.replace("VARIABLE", reason_column_name)
                tot_td = tot.replace("VARIABLE", reason_column_name)
                
                headColumns += row_td    
                detailColumns += col_td
                subtotalColumns += sub_td
                totalColumns += tot_td
                
                lineStyles += lineStyle.replace("vNUM", str(nReason))
        
        lineStyles += lineStyle.replace("vNUM", str(nReason+1))
        
        width_fix_columns = self.WIDTH_CODE + self.WIDTH_CI + self.WIDTH_NAME + self.WIDTH_CC
        width_var_columns = 730 - width_fix_columns
        
        widthOneReason = 0
        if nReason >0:
            widthOneReason = int(width_var_columns/nReason)
            
            VAR_colWidths = VAR_colWidths.replace("ONE_REASON", str(widthOneReason))
            SUB_colWidths = SUB_colWidths.replace("ONE_REASON", str(widthOneReason))
                      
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
        headColumns = headColumns.replace("HEAD_STYLE","P7")                      
        
        detailColumns = detailColumns.replace("VAR_colWidths",VAR_colWidths)       
        detailColumns = detailColumns.replace("DETAIL_STYLE","P7")
                        
        subtotalColumns = subtotalColumns.replace("SUB_colWidths",SUB_colWidths)        
        subtotalColumns = subtotalColumns.replace("SUBTOTAL_STYLE","P13")        
        
        totalColumns = totalColumns.replace("SUB_colWidths",SUB_colWidths)        
        totalColumns = totalColumns.replace("TOTAL_STYLE","P13")
                
        self.headColumns = [('\[\[headColumns\]\]', headColumns)]
        self.detailColumns = [('\[\[detailColumns\]\]', detailColumns)]
        
        self.subtotalColumns = [('\[\[subtotalColumns\]\]', subtotalColumns)]
        self.totalColumns = [('\[\[totalColumns\]\]', totalColumns)]
        
        self.totales = {}
        
        self.lineStyles = [('\[\[lineStyles\]\]', lineStyles)] 
        

    def __init__(self, cr, uid, name, context):
        super(df_hr_prepayroll_report_columns, self).__init__(cr, uid, name, context)
        
        report_config = self.pool.get('df.hr.prepayroll.report.config')
        
        if context.has_key('reference'):
            self.active_report_id = context['reference']                  
            self._get_report_config(cr,uid,self.active_report_id)
            self.localcontext.update({'detailColumns': self.detailColumns,})                        
           
        else:   
            self.active_report_id = context['active_id']
            self._get_report_config(cr,uid,self.active_report_id)                        
                                                                        
        report_config_obj = report_config.browse(cr, uid, self.active_report_id)                              
        self.localcontext['report'] = report_config_obj
        
        self.localcontext.update({            
            'headColumns': self.headColumns,            
        })
        
        self.localcontext.update({
            'cr': cr,
            'uid': uid,
            'prepayroll_id':self.prepayroll_id,
            'subtotalColumns': self.subtotalColumns,
            'totalColumns': self.totalColumns,                       
            'get_departments': self._get_departments,
            'getDates': self._getDates,
            'get_employees': self.get_employees,
            'get_values':self._get_values,
            'getSubtotal': self._getSubtotal,
            'totales': self.totales,           
            'lineStyles': self.lineStyles,
           
        })
        
    def _getDates(self,cr,uid,prepayroll_id):
        """
            Return the date of start-up and the date of end of the specified prepayroll for parameter.
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later. 
            :param prepayroll_id: ID of the prepayroll.                       
            
            :return: dictionary with
                * keys: Keys of start_date and end_date
                * values: Value as appropriate
        """
        result = {}
        obj_prepayroll = self.pool.get('df.hr.prepayroll').browse(cr,uid,prepayroll_id)
        result['start_date'] = obj_prepayroll.pay_period_id.start_date
        result['end_date'] = obj_prepayroll.pay_period_id.end_date
        return result
    
    def _getSubtotal(self,dep,column):
        """
            Return the subtotal of a department and a column posed as the report.
            
            :param self: the self object of class Python,
            :param dep: Department.
            :param column: Column.                       
            
            :return: Value of the rounded subtotal.
        """
        if not (dep and column):
            return None
        return round(self.subtotales[dep][column],2)
    
    def _get_departments(self,cr,uid,prepayroll_id):
        """
            Return the included department list in the closing of the prepayroll.
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param prepayroll_id: ID of the model Prepayroll.                                  
            
            :return: List of dictionaries with:
                  * keys: Keys of id, name and emp_ids
                  * values: Appropriate value for key. 
        """
        self.department_ids=[]
        self.subtotales = {}
        result = []
        obj_prepayroll = self.pool.get('df.hr.prepayroll').browse(cr,uid,prepayroll_id)            
        department_ids = obj_prepayroll.department_ids           
        for department_id in department_ids: 
            if department_id.id not in self.department_ids:
               self.department_ids.append(department_id.id)
        if self.department_ids:
            where = ''
            for id in self.department_ids:
                where += '%s'%(id) + ','
            where = where[0:-1]
             
            self.cr.execute('''SELECT id,name from hr_department where id in (%s) '''%where)
            for row in self.cr.fetchall():                
                emp_ids = self.pool.get('hr.employee').search(cr,uid,[('status','!=','not_hired'),('department_id','=',row[0])])
                dict = {'id': row[0], 'name': row[1],'emp_ids': emp_ids}
                result += [dict]                                 
        return result
    
    def get_employees(self,cr,uid,prepayroll_id,department_id):
        """
             Return the included employee list in the closing of an a given department.
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.
            :param prepayroll_id: ID of the model Prepayroll.
            :param department_id: ID of the model Department.                                  
            
            :return: List of employees included in the closing of an a given department
        """
        result = []
        
        obj_prepayroll = self.pool.get('df.hr.prepayroll')        
        emp_payslip_ids = obj_prepayroll.read(cr, uid,prepayroll_id,['employee_payslip_worked_days_ids'])['employee_payslip_worked_days_ids']
        
        obj_emp_payslip = self.pool.get('df.hr.employee.payslip.worked.days')
        
        obj_payslip = self.pool.get('hr.payslip.worked_days')
        
        for payslip_worked_days_ids in obj_emp_payslip.read(cr, uid,emp_payslip_ids,['payslip_worked_days_ids']):
            for payslip_id in payslip_worked_days_ids['payslip_worked_days_ids']:
                contract_id = obj_payslip.read(cr,uid,payslip_id,['contract_id'])['contract_id'][0] if obj_payslip.read(cr,uid,payslip_id,['contract_id'])['contract_id'] else None
                if contract_id:
                    department = self.pool.get('hr.contract').read(cr,uid,contract_id,['department_id'])['department_id'][0] if self.pool.get('hr.contract').read(cr,uid,contract_id,['department_id'])['department_id'] else None
                    if department and department_id == department:
                        result.append(payslip_worked_days_ids['id'])
                        break
        return result
    
    def _get_values(self,cr, uid,employee,department):
        """
             Return the values in the closing for employee and updates the totals and subtotals 
             for department for each included key in the report it. 
            
            :param self: the self object of class Python,                       
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later,
            :param employee: ID of the Employee,
            :param department:ID of the Department.             
            
            :return: List of dictionaries with
                * keys: Key of the required value
                * values: Value as appropriate
        
        """
        result = []
        res = {}
        obj_emp_payslip = self.pool.get('df.hr.employee.payslip.worked.days')
        obj_emp = obj_emp_payslip.browse(cr, uid, employee)
        read = obj_emp_payslip.read(cr,uid,employee,['employee_id'])['employee_id'] 
        res['code'] = obj_emp.employee_code_id
        res['ci'] = obj_emp.employee_ci_id
        res['name'] = read[1]
        res['cat_ocp']=self.pool.get('hr.employee').read(cr,uid,read[0],['occupational_cat_name'])['occupational_cat_name']
        
        reason_ids = df_hr_prepayroll_report_columns.reason
        if self.prepayroll_reason_ids:
            reason_ids = self.prepayroll_reason_ids
            
        for reason in reason_ids:
            columnName = self._get_reason_column_name(reason)
            name = self.pool.get('ir.model.fields').read(cr,uid,reason,['name'])['name']
            value = obj_emp_payslip.read(cr,uid,employee,[name])[name]
            res[columnName] = round(value,2)
            
            vTotal = self.totales.get(columnName,0.0)
            vTotal += value
            
            self.totales[columnName] = round(vTotal,2)
            
            vSubtotDep = self.subtotales.get(department,{})
            vSubtot = vSubtotDep.get(columnName,0.0)
            vSubtot += value
            
            vSubtotDep[columnName] = vSubtot
            self.subtotales[department] = vSubtotDep
            
        result.append(res)
        return result
        
        
    def _get_prefix_reason_column(self):
        """
             Return a string with the prefix 'column'
             
            :param self: the self object of class Python. 
                        
            :return: String with the prefix 'column'
        """
        return self.prefix_reason_column
    
    def _get_reason_column_name(self, reason_id):        
        """
             To receive for parameter a key invokes the _get_prefix_reason_column method 
             to concatenate you the prefix 'column'.
             
            :param self: the self object of class Python.
            :param reason_id: ID of the reason.  
                        
            :return: False or string 
        """
        if not reason_id:
            return False
        
        return '%s%s'%(self._get_prefix_reason_column(), reason_id)

class df_hr_prepayroll_report_wizard(osv.osv_memory):
    """
        Solution of Desoft that launches the wizard in order that the user confirm or refuses 
        print the report of the prepayroll.
    """      
    _name = 'df.hr.prepayroll.report.wizard'
    _inherit = 'df.hr.prepayroll.report.wizard'

    def print_report(self, cr, uid, ids, context=None):
        """
             Print the selected report.
             :param self: the self object of class Python,
             :param cr: the current row, from the database cursor,
             :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later. 
             :param ids: ids that referenced in the view.                                 
             :param context: additional data from the view.
                
             :return: dictionary with Description of the action to execute
         """
        if context is None:
            context = {}
        
        report_id = context.get('reference', None)
        if report_id is None:
            return {}
        
        cr.execute("""SELECT rsr.order, sr.id, rsr.leaded,rc.name
                        FROM 
                              df_hr_prepayroll_report_config rc, 
                              ir_model_fields sr, 
                              df_hr_prepayroll_crosstab rsr
                        WHERE 
                              rc.id = rsr.report_id AND sr.id = rsr.reason_id 
                              AND rc.id=""" + str(report_id) + " ORDER BY rsr.order")
        
        res_query = cr.dictfetchone()
        if not res_query:
            return {                    
                'type': 'ir.actions.act_window',
                'name': _('Report definition error!'),
                'view_mode': 'form',
                'res_model' : 'df.hr.prepayroll.report.definition.error.message',
                'view_type' : 'form',
                'target' : 'new',
                'width':'30'
                } 
          
        res = self.read(cr, uid, ids, [], context=context)
        res = res and res[0] or {}
        data = {}                
        data['form'] = res
        
        str_name = _('%s report') 
        report_name = 'report.'+str_name%res_query['name']
        name = str_name%res_query['name']
        
        if not report.report_sxw2.report_sxw2._services.has_key(report_name):
            report.report_sxw2.report_sxw2(report_name, 'df.hr.prepayroll', 'addons/df_hr_prepayroll/report/df_hr_prepayroll_report_columns.rml', parser=df_hr_prepayroll_report_columns,header="internal landscape")                 
        
        return {
            'type': 'ir.actions.report.xml',
            'report_name': name,
            'datas': data,
    }
        
df_hr_prepayroll_report_wizard()

class df_hr_prepayroll_report_definition_error_message(osv.osv_memory):
    """
        Solution of Desoft to manage the error messages of the report.
    """ 
    _name = "df.hr.prepayroll.report.definition.error.message"
    _description = "Report definition error message"
    
df_hr_prepayroll_report_definition_error_message()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
