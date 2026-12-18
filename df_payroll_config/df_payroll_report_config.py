# -*- coding: utf-8 -*-

from osv import fields, osv
import addons
import re
import os

from tools.translate import _

class hr_payroll_report_config_salary_rule(osv.osv):
    """
    Salary Rules related to reports definitions
    """
    
    _name = 'hr.payroll.report.config.salary.rule'
        
    _columns = {
        'rule_id':fields.many2one('hr.salary.rule', 'Salary Rule', required=True, ondelete='cascade',
                                  domain="[('id','in', eval(parent.rule_payroll_ids_char))]"),
        'leaded':fields.char('Leaded', size=11, required=True),
        'order':fields.integer('Order'),
        'report_id':fields.many2one('hr.payroll.report.config', 'No Report', ondelete='cascade'),
    }
    
    def _get_report_columns(self,cr,uid,report_id,context=None):
        """
        Return salary rules id used to get value of columns for a the report definition.

        @param cr: cursor to database
        @param uid: id of current user
        @param report_id: report id
        @param context: context arguments, like lang, time zone

        @return: returns a dictionary where the 'value' key contain a list
         of salary rules id used to get value of columns for a the report definition.
        """
        lista = []
        
        if report_id:
            columns_ids = self.search(cr,uid,[('report_id','=',report_id),], context=context)
            
            for column in self.browse(cr,uid,columns_ids,context=context):
                lista.append(column.rule_id.id)
                 
        return lista
    
    def _check_unique_rule(self, cr, uid, ids, context=None):
        
        if ids:
            asset = self.browse(cr, uid, ids[0], context=context)
            count = self.search(cr, uid, [('report_id', '=', asset.report_id.id),('rule_id', '=', asset.rule_id.id),], context=None, count=True)
            return count == 1
    
    _constraints = [            
        (_check_unique_rule, _('The salary rule can only be once per report.'),
            ['rule_id']),
    ]
        
hr_payroll_report_config_salary_rule()

class df_payroll_report_wizard(osv.osv_memory):
    """
    Wizard for payroll's report
    """
        
    _name = 'df.payroll.report.wizard'
    
df_payroll_report_wizard()

class hr_payroll_report_config(osv.osv):
    """
    Report definitions
    """
    
    _name = 'hr.payroll.report.config'
    _description = 'Reports Definitions'
    
    def _get_rules_from_payroll_char(self, cr, uid, ids, name, args, context=None):
        """
        Return salary rules id used to get value of columns for a the report definition.

        @param cr: cursor to database
        @param uid: id of current user
        @param ids: list of ids for which name should be read
        @param name: list of function fields.
        @param args: other arguments
        @param context: context arguments, like lang, time zone

        @return: returns an string containing a list of salary rules id used to get value
        of columns for a the report definition.
        """
        result = {}
        
        for id in ids:
            report = self.browse(cr, uid, id, context=context)
            payroll = report.payroll_id
            
            if not payroll:
                continue
            
            rule_ids = self.pool.get('hr.payroll.report.config.salary.rule')._get_report_columns(cr,uid,id,context=context)
            
            lista = []
            for rule in payroll.rule_ids:
                if rule.id not in rule_ids:
                    lista.append(rule.id)                    
                    
            result[id] = str(lista)
                            
        return result
    
    def onchange_payroll(self, cr, uid, ids, payroll_id=False,context=None):
        
        result = {}
        
        if payroll_id:
            rule_ids = []
            payroll_obj = self.pool.get('hr.payroll')
            for rule in payroll_obj.browse(cr,uid,payroll_id,context=context).rule_ids:
                rule_ids.append(rule.id)
            
            result = {'value': {
                    'rule_payroll_ids_char':str(rule_ids),
                    'payroll_id_copy':payroll_id,
                    }
                }
            if rule_ids:
                amount_to_pay_rule_id = payroll_obj.get_amount_to_pay_rule_id(cr, uid, payroll_id, context=context)
                if amount_to_pay_rule_id:
                    result['value']['rule_ids'] = [(0, 0, {'rule_id':amount_to_pay_rule_id,
                                                           'leaded':'A.Cobrar',
                                                           'order': 0,
                                                           }),]
                    result['value']['rule_payroll_ids_char'] = str(rule_ids.remove(amount_to_pay_rule_id))
        return result
    
    payroll_rules = []
    def onchange_rule_ids(self, cr, uid, ids, rule_ids=False,payroll_id=False, context=None):
        
        n_to_delete = 0
        posssible_rule_ids = []
        
        if payroll_id:
            if not self.payroll_rules:
                self.payroll_rules = [rule_id for rule_id, id in self.pool.get('hr.payroll').
                                  get_all_rules(cr, uid, [payroll_id], context=context)]
            posssible_rule_ids = self.payroll_rules
            
        for op,col_id, t1 in rule_ids:
            if op ==2:
                n_to_delete += 1
                rule_id = self.pool.get('hr.payroll.report.config.salary.rule'
                                            ).browse(cr,uid,col_id,context=context).rule_id.id
                if rule_id not in posssible_rule_ids:
                    posssible_rule_ids.append(rule_id)
            else:
                if not col_id:
                    rule_id = t1['rule_id']
                else:
                    rule_id = self.pool.get('hr.payroll.report.config.salary.rule'
                                            ).browse(cr,uid,col_id,context=context).rule_id.id
                if rule_id in posssible_rule_ids:
                    posssible_rule_ids.remove(rule_id)
                
        values = {'rule_payroll_ids_char':str(posssible_rule_ids)}
            
        if (not rule_ids or n_to_delete == len(rule_ids)):
            options = {'payroll_id': {'readonly': False}}
        else:
            options = {'payroll_id': {'readonly':True}}
            
        return {'value':values, 'options':options}
        
    _columns = {
        'name':fields.char('Name', size=256, required=True, help='The name just admit letters and blanks.'),
        'service_name':fields.char('Reference', size=256, required=True, help='The reference just admit letters, numbers and underscore.'),
        'payroll_id':fields.many2one('hr.payroll','Payroll', required=True, ondelete='cascade'),
        'payroll_id_copy': fields.integer(string='Payroll id copy'),
        'rule_ids':fields.one2many('hr.payroll.report.config.salary.rule', 'report_id', 'Salary Rules'),
        'page_format': fields.selection([('a4', 'A4'), ('letter', 'Letter'), ('user', 'User')], 'Format', required=True),
        'width': fields.float('Width'),
        'height': fields.float('Height'),
        'orientation': fields.selection([('portrait', 'Portrait'), ('landscape', 'Landscape')], 'Orientation',),
        'left_margin': fields.float('Left'),
        'right_margin': fields.float('Right'),
        'top_margin': fields.float('Top'),
        'bottom_margin': fields.float('Bottom'),
        'corporate_header_footer': fields.boolean('Active'),
        'logo': fields.binary('Report Logo'),
        'title': fields.char('Report Title', size=200),
        'rml_header1': fields.char('Report Header', size=200),
        'rml_footer1': fields.char('General Information Footer', size=200),        
        'rml_header': fields.text('RML Header'),
        'active_change': fields.boolean('Active'),
        'rule_payroll_ids_char': fields.function(_get_rules_from_payroll_char, type='char',relation='hr.salary.rule',
                                                 string='Filtered rules'),
        'action_id': fields.integer(string='Action id asociated.'),
        'menuitem_id': fields.integer(string='Menuitem id asociated.'),
        'filter_ids':fields.one2many('hr.payroll.report.filter', 'report_id', 'Filters', required=False),
        'departments_ids':fields.many2many('hr.department', 'hr_department_rel', 'report_id', 'department_id', 'Filtered departments.'),
        'payroll_report': fields.boolean(string="It is a payroll's report.", help="If checked, amount to pay rule is fixed."),
    }
    
    def _check_amount_to_pay_rule_id_present(self, cr, uid, report_id, context=None):
        """
        Check if amount to pay rule id is present as a column in the report.

        @param cr: cursor to database
        @param uid: id of current user
        @param ids: list of ids for which name should be read
        @param name: list of function fields.
        @param args: other arguments
        @param context: context arguments, like lang, time zone

        @return: returns 'True' if if amount to pay rule id is present as a column in the
        report, otherwise 'False'
        """

        if not report_id:
            return False        
        report = self.browse(cr, uid, report_id, context=context)
        if report.payroll_report:
            amount_to_pay_rule_id = self.pool.get('hr.payroll').get_amount_to_pay_rule_id(cr, uid, report.payroll_id.id, context=context)
            if amount_to_pay_rule_id:
                res = self.pool.get('hr.payroll.report.config.salary.rule').search(cr, uid, [('report_id', '=', report_id),('rule_id', '=', amount_to_pay_rule_id)], context=context, count=1)
                if res == 0:
                    rule = self.pool.get('hr.salary.rule').browse(cr, uid, amount_to_pay_rule_id, context=context)
                    raise osv.except_osv(_('Error'), _("'%s' salary rule must be present in a columns list, because you are defining a payroll's report.")%(rule.name))
        return True
    
    def create(self, cr, uid, vals, context=None):
        if 'payroll_id_copy' in vals:
            vals['payroll_id'] = vals['payroll_id_copy']
            
        report_id = super(hr_payroll_report_config, self).create(cr, uid, vals, context=context)
        
        self._check_amount_to_pay_rule_id_present(cr, uid, report_id, context=context)
        
        #Creating the action
        val = {
               'name': vals['name'],
               'res_model': 'df.payroll.report.wizard',
               'view_type': 'form',
               'view_mode': 'form',
               'context': {'reference': report_id},
               'target' : 'new',
        }
        action_id = self.pool.get('ir.actions.act_window').create(cr, uid,val,context = context)
        
        #Creating menuitem for the action
        menu_pool = self.pool.get('ir.ui.menu')
        
        model_data_obj = self.pool.get('ir.model.data')
        model,parent_id = model_data_obj.get_object_reference(cr, uid, 'df_payroll_config', 'desoft_payroll_report')
                
        if parent_id:
            menuitem_id = menu_pool.create(cr, uid, {
                    'name': vals['name'],
                    'parent_id': parent_id,
                    'action': 'ir.actions.act_window,%d' % (action_id,),
                }, context = context)
            
            self.write(cr, uid, [report_id], {'action_id':action_id,
                                            'menuitem_id':menuitem_id},
                       context = context)
        
        self.pool.get('ir.actions.report.xml').create(cr, uid,{'auto':False,
                        'header':False,
                        'model':'df.payroll.report.wizard',
                        'name':vals['name'],
                        'report_rml':'df_payroll/report/df_payroll_report.rml',
                        'report_name': vals['service_name'],
                        },context = context)

        return report_id
  
    def unlink(self, cr, uid, ids, context=None, check=True):
        
        menu_pool = self.pool.get('ir.ui.menu')
        action_pool = self.pool.get('ir.actions.act_window')
        
        for report in self.browse(cr, uid, ids, context=context):
            if report.menuitem_id != 0:
                menu_pool.unlink(cr, uid, [report.menuitem_id], context=context)
            
            if report.action_id != 0:
                action_pool.unlink(cr, uid, [report.action_id], context=context)
                
            rep_act_ids = self.pool.get('ir.actions.report.xml').search(cr, uid, 
                            [('report_rml', '=', 'df_payroll/report/df_payroll_report.rml'),
                             ('report_name', '=', _('%s report')%report.name),
                             ], context=context)
            self.pool.get('ir.actions.report.xml').unlink(cr, uid, rep_act_ids, context=context)
            
        return super(hr_payroll_report_config, self).unlink(cr, uid, ids, context=context)
    
    def write(self, cr, uid, ids, vals, context=None):
        if 'payroll_id_copy' in vals:
            vals['payroll_id'] = vals['payroll_id_copy']
            
        result = super(hr_payroll_report_config, self).write(cr, uid, ids, vals, context=context)
        
        for id in ids:
            self._check_amount_to_pay_rule_id_present(cr, uid, id, context=context)
        
        return result
  
    def _check_report_unique_service_name(self, cr, uid, ids, context=None):
        asset = self.browse(cr, uid, ids[0], context=context)
        count = self.search(cr, uid, [('service_name', '=', asset.service_name),], context=None, count=True)
        return count == 1

    def _check_report_service_name(self, cr, uid, ids, context=None):
        obj = self.browse(cr, uid, ids[0], context=context)
        if obj.service_name != False:
            if re.match("^[a-zA-Z0-9_]+$", obj.service_name):
                return True
            else:
                return False
            
    def _check_report_name_spaces(self, cr, uid, ids, context=None):
        obj = self.browse(cr, uid, ids[0], context=context)
        if obj.name != False:
            if obj.name.isspace():
                return False
            else:
                return True
    
    def _check_report_name(self, cr, uid, ids, context=None):
        obj = self.browse(cr, uid, ids[0], context=context)
        if obj.name != False:
            #if re.match("^[a-zA-Z ]+$", obj.name):
            if re.match("^[a-zA-Z u'\xc1'u'\xe1'u'\xc9'u'\xe9'u'\xcd'u'\xed'u'\xd3'u'\xf3'u'\xda'u'\xfa'u'\xdc'u'\xd1'u'\xf1'u'\xf2']+$", obj.name):    
                return True
            else:
                return False
    
    def _check_positive_width(self, cr, uid, ids, context=None):
        obj = self.browse(cr, uid, ids[0], context=context)
        if obj.name != False:
            if obj.width > 0:
                return True
            else:
                return False
            
    def _check_positive_height(self, cr, uid, ids, context=None):
        obj = self.browse(cr, uid, ids[0], context=context)
        if obj.name != False:
            if obj.height > 0:
                return True
            else:
                return False       
    
    def _check_positive_left_margin(self, cr, uid, ids, context=None):
        obj = self.browse(cr, uid, ids[0], context=context)
        if obj.name != False:
            if obj.left_margin >= 0:
                return True
            else:
                return False

    def _check_positive_right_margin(self, cr, uid, ids, context=None):
        obj = self.browse(cr, uid, ids[0], context=context)
        if obj.name != False:
            if obj.right_margin >= 0:
                return True
            else:
                return False

    def _check_positive_top_margin(self, cr, uid, ids, context=None):
        obj = self.browse(cr, uid, ids[0], context=context)
        if obj.name != False:
            if obj.top_margin >= 0:
                return True
            else:
                return False

    def _check_positive_bottom_margin(self, cr, uid, ids, context=None):
        obj = self.browse(cr, uid, ids[0], context=context)
        if obj.name != False:
            if obj.bottom_margin >= 0:
                return True
            else:
                return False
    
    def _check_report_columns_number(self, cr, uid, ids, context=None):
        obj = self.browse(cr, uid, ids[0], context=context)
        if not obj.rule_ids:
            return False
        return True
                        
    _constraints = [
        (_check_report_name, _('The name just admit letters and blanks.'),
            ['name']),
        (_check_report_name_spaces, _('The name must have at least one letter.'),
            ['name']),                              
        (_check_report_unique_service_name, _('The reference must be unique.'),
            ['service_name']),
        (_check_report_service_name, _('The reference just admit letters, numbers and underscore.'),
            ['service_name']),
        (_check_positive_width, _('The width must be greater than 0 (ex. 1,2,3,4...).'),
            ['width']),
        (_check_positive_height, _('The height must be greater than 0 (ex. 1,2,3,4...).'),
            ['height']),
        (_check_positive_left_margin, _('The left margin must be greater than 0 or equal (ex. 0,1,2,3,4...).'),
            ['left_margin']),
        (_check_positive_right_margin, _('The right margin must be greater than 0 or equal (ex. 0,1,2,3,4...).'),
            ['right_margin']),
        (_check_positive_top_margin, _('The top margin must be greater than 0 or equal (ex. 0,1,2,3,4...).'),
            ['top_margin']),
        (_check_positive_bottom_margin, _('The bottom margin must be greater than 0 or equal (ex. 0,1,2,3,4...).'),
            ['bottom_margin']),
        (_check_report_columns_number, _('The report must has at least one column.'),
            ['rule_ids']),
        ]
    
    _sql_constraints = [('name_uniq', 'unique (name)', 'The name must be unique !')]
    
    def _get_logo(self, cr, uid, ids):
        logo_image = open(os.path.join( addons.get_module_path('df_payroll'), 'report', 'payroll_report_logo.png'), 'rb') .read().encode('base64')
        return logo_image

#    _header_main = """
#    <header>
#    <pageTemplate>
#        <frame id="first" x1="1.3cm" y1="2.5cm" height="%s" width="19.0cm"/>
#        <pageGraphics>
#            <!-- You Logo - Change X,Y,Width and Height -->
#            <image x="1.3cm" y="%s" height="40.0" >[[ report.logo or removeParentNode('image') ]]</image>
#            <setFont name="DejaVu Sans" size="8"/>
#            <fill color="black"/>
#            <stroke color="black"/>
#            <lines>1.3cm %s 20cm %s</lines>
#
#            <drawRightString x="20cm" y="%s">[[ report.rml_header1 ]]</drawRightString>        
#
#            <!--page bottom-->
#
#            <lines>1.2cm 2.15cm 19.9cm 2.15cm</lines>
#
#            <drawCentredString x="10.5cm" y="1.7cm">[[ report.rml_footer1 ]]</drawCentredString>    
#            <drawCentredString x="10.5cm" y="0.8cm">Usuario : [[ user.name ]] - Página: <pageNumber/></drawCentredString>
#        </pageGraphics>
#    </pageTemplate>
#    </header>"""
#    _header_a4 = _header_main % ('23.0cm', '27.6cm', '27.7cm', '27.7cm', '27.8cm')
#    _header_letter = _header_main % ('21.3cm', '25.9cm', '26.0cm', '26.0cm', '26.1cm') 
    
    _header_main = """
    <header>
    <pageTemplate>
        <frame id="first" x1="1.3cm" y1="2.5cm" height="%s" width="WIDTH_FRAME"/>
        <pageGraphics>
            <lines>1.2cm 1.4cm WIDTH_FRAME 1.4cm</lines>    
            <drawCentredString x="POS_X_CENTER" y="0.8cm">Usuario : [[ user.name ]] - Página: <pageNumber/></drawCentredString>
        </pageGraphics>
    </pageTemplate>
    </header>"""
    
    _header_a4 = _header_main % ('23.0cm')
    _header_letter = _header_main % ('21.3cm')        
    
    def _get_header_corporate(self, cr, uid, ids):
        report_config_obj = self.browse(cr, uid, ids)  
        if report_config_obj:  
            cr.execute("SELECT header FROM ir_act_report_xml WHERE report_name=%s ORDER BY id", (report_config_obj.service_name,))
            v = cr.dictfetchone()
            return {'value': v}      
        return False
    
    _defaults = {        
        'width': lambda *a: 11.0,
        'height': lambda *a: 8.50,
        'left_margin': lambda *a: 0.50,
        'right_margin': lambda *a: 0.50,
        'top_margin': lambda *a: 0.50,
        'bottom_margin': lambda *a: 0.50,
        'page_format': 'letter',
#        'orientation': 'landscape',
#        'corporate_header_footer': _get_header_corporate,        
        'rml_header': _header_letter,
        'logo': _get_logo        ,
        'rule_payroll_ids_char': "[]",
        'payroll_report': True,
    }
    
    def on_change_corporate(self, cr, uid, ids, header, context=None):                      
        v = {}  
        v['corporate_header_footer'] = header        
        report_config_obj = self.browse(cr, uid, ids)  
        if report_config_obj:                                                          
            cr.execute("UPDATE ir_act_report_xml SET header=%s WHERE report_name=%s", (header, report_config_obj[0].service_name))
            return {'value': v} 
    
    def onchange_page_format(self, cr, uid, ids, page_format):
        v = {}
        if page_format == 'letter':
                v['width'] = 11.00
                v['height'] = 8.50
                v['rml_header'] = self._header_letter
                v['orientation'] = 'landscape'
        else:        
            v['rml_header'] = self._header_a4
            if page_format == 'a4':        
                v['width'] = 11.69
                v['height'] = 8.27
                v['orientation'] = 'landscape'
            
        v['active_change'] = False                
        return {'value': v}
    
    def onchange_orientation(self, cr, uid, ids,orientation,page_format,width,height):
        
        dictWidth = {'letter':{'portrait':8.50,'landscape':11.00,},'a4':{'portrait':8.27,'landscape':11.69,}}
        dictHeight = {'letter':{'portrait':11.00,'landscape':8.50,},'a4':{'portrait':11.69,'landscape':8.27,}}
        
        v = {}
        v['active_change'] = False
        
        if page_format != 'user':
            v['width'] = dictWidth[page_format][orientation]
            v['height'] = dictHeight[page_format][orientation]
        else:
            if orientation == 'landscape':
                if width >= height:
                    v['width'] = width
                    v['height'] = height
                else:
                    v['width'] = height
                    v['height'] = width
            else:
                if width <= height:
                    v['width'] = width
                    v['height'] = height
                else:
                    v['width'] = height
                    v['height'] = width
                
        return {'value': v}

    def onchange_width(self, cr, uid, ids, active_change):
        v = {}  
        if active_change:                  
            v['page_format'] = 'user'
        #v['active_change'] = True               
        return {'value': v}  
    
    def onchange_height(self, cr, uid, ids, active_change):
        v = {}  
        if active_change:                  
            v['page_format'] = 'user' 
        v['active_change'] = True
        return {'value': v}
    
    def default_values_styles(self, cr, uid, ids, context=None):
        _defaults = {        
                     'width': 11.00,
                     'height': 8.50,
                     'left_margin': 0.50,
                     'right_margin': 0.50,
                     'top_margin': 0.50,
                     'bottom_margin': 0.50,
                     'active_change': 1,
                     'page_format': 'letter',
                     'rml_header': self._header_letter,
                     #'orientation': 'landscape',
                     'payroll_report': True,
        }
        for report_config in self.browse(cr, uid, ids, context=context):
            self.write(cr, uid, [report_config.id], _defaults, context=context)
        return True
    
hr_payroll_report_config()

class hr_payroll_report_filter(osv.osv):
    """
    Report filters.
    The basic function is compare two salary rules.
    """
    _name = 'hr.payroll.report.filter'
    _description = 'Report filters'
    
    def _get_rules_from_payroll(self, cr, uid, ids, name, args, context=None):
        """
        Return salary rules id used to get value of columns for the report filter definition.

        @param cr: cursor to database
        @param uid: id of current user
        @param ids: list of ids for which name should be read
        @param name: list of function fields.
        @param args: other arguments
        @param context: context arguments, like lang, time zone

        @return: returns an string containing a list of salary rules id used to get value
        of columns for a the report filter definition.
        """

        result = {}
        for id in ids:
            validation = self.browse(cr, uid, id, context=context)
            payroll = validation.payroll_id
            
            if not payroll:
                continue
            
            lista = []
            for rule in payroll.rule_ids:
                lista.append(rule.id)                    
                    
            result[id] = str(lista)
                            
        return result
    
    _columns = {
        'name':fields.char('Name', size=256, required=True),
        'report_id': fields.many2one('hr.payroll.report.config', 'Report config', required=True, ondelete='cascade'),
        'payroll_id': fields.related('report_id', 'payroll_id', type='many2one', relation='hr.payroll', string='Payroll', store=True, readonly=True),
        'rule_one':fields.many2one('hr.salary.rule', 'First rule', required=True),
        'operator':fields.selection([
                       ('<','<'), ('<=','<='),
                       ('>','>'), ('>=','>='),
                       ('==','=='), ('<>','<>')
                   ],'Operator', required=True),
        'rule_two':fields.many2one('hr.salary.rule', 'Second rule', required=True),
        'rules_id': fields.function(_get_rules_from_payroll, type='char', string='Filtered rules',stored=True),
    }
    
    def _get_default_payroll(self, cr, uid, context=None):
        if not context:
            context = {}
        payroll_id = context.get('payroll_id',None)
        return payroll_id 
    
    _defaults = {
        'payroll_id': _get_default_payroll,
    }
    
    def onchange_payroll(self, cr, uid, ids, payroll_id=False,context=None):
        
        rule_ids = []
        
        if payroll_id:
            for rule in self.pool.get('hr.payroll').browse(cr,uid,payroll_id,context=context).rule_ids:
                rule_ids.append(rule.id)
                
        return {'value': {
                    'rule_one':None,
                    'rule_two':None,
                    'operator': None,
                    'rules_id': str(rule_ids),
                    }
                }
hr_payroll_report_filter()
