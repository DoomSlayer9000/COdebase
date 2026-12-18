'''
Created on 07/01/2013

@author: rrcruz
'''
import tools
from osv import fields, osv
from tools.translate import _

class df_hr_employee_overpassed_medic_card_date_rpt(osv.osv):
    _name = "df.hr.employee.overpassed.medic.card.date.rpt" 
    _description = "Employees with overpassed medical card"
    _auto = False
    
    def _get_lang(self, cr, uid, ids, name=None, arg=None, context=None):
        lang = None
        if 'lang' in context:
            if context['lang'].startswith('es_'):
                lang = 'es' 
            elif context['lang'].startswith('en_'):
                lang = 'en'
            else:
                lang = context['lang']          
        return {}.fromkeys(ids,lang)
    
    _columns = {
        'name': fields.char('Full Name',size=256, readonly=True),
        'code': fields.char('Code',size=32, readonly=True),
        'position_id': fields.many2one('df.hr.position','Position', readonly=True),
        'department_id': fields.many2one('hr.department','Department', readonly=True),
        'lang': fields.function(_get_lang, type='char', string='Lang'),
    }
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'df_hr_employee_overpassed_medic_card_date_rpt')
        cr.execute("""create or replace view df_hr_employee_overpassed_medic_card_date_rpt as (
                        select
                            e.id,
                            r.code,
                            e.full_name as name,
                            e.position_id,
                            e.department_id            
                        from 
                            public.hr_employee e,
                            public.resource_resource r
                        where
                            e.resource_id = r.id and
                            e.overpassed_medic_exam_date is not null and
                            ( 
                                e.overpassed_medic_exam_date <= CURRENT_DATE
                                or
                                (
                                   date_part('year',e.overpassed_medic_exam_date) = date_part('year',CURRENT_DATE) and
                                   date_part('month',e.overpassed_medic_exam_date) = date_part('month',CURRENT_DATE)
                                )or
                                (
                                   date_part('year',e.overpassed_medic_exam_date) = date_part('year',CURRENT_DATE) and
                                   date_part('month',e.overpassed_medic_exam_date) = date_part('month',CURRENT_DATE) + 1 and
                                   date_part('day',e.overpassed_medic_exam_date) <= date_part('day',CURRENT_DATE)  
                                )or
                                (
                                   date_part('year',e.overpassed_medic_exam_date) > date_part('year',CURRENT_DATE) and
                                   date_part('month',e.overpassed_medic_exam_date) = 1 and  
                                   date_part('day',e.overpassed_medic_exam_date) <= date_part('day',CURRENT_DATE)
                                )                            
                            )         
                  )""") 
      
    def view_employee_details(self, cr, uid, ids, context=None):
        if context is None:
            context = {} 
        employee_id = self.read(cr,uid,ids[0],['id'])['id']    
        models_data = self.pool.get('ir.model.data')
        # Get form and tree views
        form_view = models_data.get_object_reference(cr, uid, 'df_hr_base', 'view_employee_form_inherit')
        return  {
                  'name':_('Employee'),
                  'context':context,
                  'view_type': 'form',
                  'view_mode': 'form',
                  'res_model': 'hr.employee',
                  'view_id': False,
                  'res_id': employee_id,
                  'views': [(form_view and form_view[1] or False, 'form')],
                  'type': 'ir.actions.act_window',
                  #'target': 'new',
                } 
        return res  
                    

df_hr_employee_overpassed_medic_card_date_rpt()

