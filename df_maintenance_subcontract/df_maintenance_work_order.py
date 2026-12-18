from osv import osv, fields
from tools.translate import _
from datetime import date, time, datetime, timedelta

AVAILABLE_STATES = [
    ('draft', 'Draft'),
    ('proform', 'Proform'),
    ('pending', 'Pending'),
    ('approval', 'Approved'),
    ('active', 'Active'),
    ('cancel', 'Cancelled'),
    ('done', 'Closed')
]

class df_maintenance_subcontract_work_order(osv.osv):
    _name = 'df.maintenance.work.order'
    _inherit = 'df.maintenance.work.order'
    
    
    def _check_work_order_evaluate_only_one(self, cr, uid, ids, field, args, context):
        result = {}
        work_order_obj = self.browse(cr, uid, ids[0])
        if(work_order_obj.partner_id):            
            evaluation_suppliers_ids = work_order_obj.evaluation_supplier_ids            
               
            for eval in evaluation_suppliers_ids:
                if eval.work_order_id.id == work_order_obj.id:
                    return {ids[0]:True}
             
        return {ids[0]:False}
    
    def _check_can_close(self, cr, uid, ids):
         orders = [ot for ot in self.browse(cr, uid, ids) if ot.state == 'closed']
         for order in orders:                
                if order.type_operation == 'external':
                    if not order.contract_id or not order.work_order_evaluate_only_one:
                        return False                                        
         return True         
    
    def _msg_state(self, cr, uid, ids, context):
        context= context or {};
        errors = []
        user_pool = self.pool.get('res.users')
        user = user_pool.browse(cr,uid, uid, context=context)
        context['lang']= user.context_lang
        orders = self.browse(cr, uid, ids)
        for order in orders:               
            if order.type_operation == 'external':
                if not order.contract_id:
                    errors.append(_("- Must contract a partner for the completion field."))
                if not order.work_order_evaluate_only_one:
                    errors.append(_("- Must evaluate a partner for the completion field."))
            if len(errors): 
                raise osv.except_osv(_("You cannot close work order [%s].") % \
                                     order.order_no, "\n".join(errors))
    
    
    def eval_partner(self, cr, uid, ids, context=None):
        context= context or {};
              
        res_partner_obj = self.pool.get('res.partner') 
        partners_ids = res_partner_obj.search(cr, uid, 
                                        [('supplier','=',True)], context=context)
        if(partners_ids):
            return {
                'name': _('Evaluate partner'),
                'view_type': 'form',
                'view_mode': 'form',
                'res_model': 'df.maintenance.subcontract.indicator',            
                'type': 'ir.actions.act_window',
                'target': 'new',
                
                'context': context
            }
        else: 
            raise osv.except_osv("Error",_("""There are no associated Maintenance Objects Plan Type selected."""))
    
    
        
    def contract_partner(self, cr, uid, ids, context=None):
        context= context or {};
        #obj_sub.create(cr, uid,{'date':record['date'],'invoice_id':record['id'],'total_amount':record['total_amount'],'partner_id'artner,'currency_id':currency_id}, context=None)        
        work_order = self.browse(cr, uid, ids[0], context)
        vigency_days = timedelta(365)        
        filing_date = datetime.strftime(datetime.today(), '%Y-%m-%d')
        start_date = datetime.strptime(filing_date, '%Y-%m-%d')
        vigency_date = start_date + vigency_days
        #vigency_days = timedelta(contract_type.number_days and (int)(contract_type.number_days) or 365)                             
         
        df_contract = self.pool.get('df.contract')
        res=df_contract.create(cr,uid,{'purchases':True,'sales':False, 'type':'contract', 'name':'Manintenace to %s'%(work_order.object_id.name),
                                   'validity_date':vigency_date.strftime('%Y-%m-%d'),
                                   'current_date': date.today().strftime('%Y-%m-%d'),
                                   'emission_date':date.today().strftime('%Y-%m-%d'),
                                   'filing_date':date.today().strftime('%Y-%m-%d'),
                                   'partner_id':work_order.partner_id.id,
                                   'number':False,
                                   'serie':0,'partner_address_id':work_order.partner_address_id.id,
                                   'client_ref':False,                                   
                                   },context)
        contract_success = self.write(cr, uid, ids,{ 'contract_id':res})
        if(contract_success):
            message = _("Created %s from Work Order %s, go to the Purchases/Procurement menu to manage it.") % ('contract', work_order.number)
            self.log(cr, uid, ids[0], message)
        
        return res                                 
    
    def onchange_partner_id(self, cr, uid, ids, partner_id):
        """Gives current partner address thats belong partner
        :param partner_id: if partner_id is false return false anyway
        """
        partner = self.pool.get('res.partner')
        work_order_ids = self.search(cr, uid, [('partner_id', '=', partner_id)])
        contract_id =''
        number=''
        filing_date =''
        current_date =''
        state_contract=''
        
        if len(work_order_ids)>0:
            
            work_order_obj = self.browse(cr, uid, work_order_ids[0])
            contract = self.pool.get('df.contract') 
            contract_obj = contract.browse(cr, uid, work_order_obj.contract_id.id)
            
            contract_id = contract_obj.id
            number = contract_obj.number    
            filing_date = contract_obj.filing_date
            current_date = contract_obj.current_date 
            state_contract = contract_obj.state   
                                         
        
        if not partner_id:               
            return {'value': { 'partner_address_id': False,
                               'contract_id':False} }                
               
        supplier_address = partner.address_get(cr, uid, [partner_id], ['default'])
        
        indicators_ids = self.pool.get('df.maintenance.subcontract.indicator').search(cr, uid, [('partner_id','=',partner_id)])        
#         raise osv.except_osv("Error", str(partner_id))
            
        #supplier = partner.browse(cr, uid, partner_id)                
               
        return { 'value': { 'partner_address_id': supplier_address['default'],
                            'contract_id': contract_id,
                            'number': number,
                            'filing_date': filing_date,
                            'current_date': current_date,
                            'state_contract': state_contract,
                            'evaluation_supplier_ids':indicators_ids
                            } }
    
    
    def onchange_partner_address_id(self, cr, uid, ids, add, email=False):
        """This function returns value of partner email based on Partner Address
        """
        if not add:
            return {'value': {'email_from': False, 'country_id': False}}
        address = self.pool.get('res.partner.address').browse(cr, uid, add)
        return {'value': {'email_from': address.email, 'phone': address.phone,'country_id': address.country_id.id}}
    
    
    def _get_partner_indicators(self, cr, uid, ids, field, args, context):
        result = {}
        work_order_obj = self.browse(cr, uid, ids[0], context)
        indicators_ids = self.pool.get('df.maintenance.subcontract.indicator').search(cr, uid, [('partner_id','=',work_order_obj.partner_id.id)],
                                     context=context)        
        #work_orders = self.browse(cr, uid, ids, context=context)
        result[ids[0]]=indicators_ids        
        return result
    
    
                                
                       
    
    _columns = {        
        'type_operation': fields.selection([('internal', 'Internal'),
                    ('external', 'External')],
                    "Operation type", required=True),
       # 'phone': fields.char("Phone", size=64, readonly=True),
        'phone': fields.related('partner_id','phone', string ='Phone',readonly=True, type='char'),
      #  'email_from': fields.char('Email', size=128, help="E-mail address of the supplier", select=1, readonly=True),
        'email_from': fields.related('partner_id', 'email',help="E-mail address of the supplier", string= 'Email', readonly=True),
        'partner_id': fields.many2one('res.partner','Supplier', domain=[('supplier','=',True)]),
        #'partner_address_id': fields.related('partner_id','partner_address_id',
         #        string='Address', type='many2one',readonly=True),
         'partner_address_id': fields.many2one('res.partner.address','Address',domain=[('partner_id','=','partner_id')]),        
       # 'country_id': fields.many2one('res.country', 
        #         'Country'),
        #'evaluation_supplier_ids':fields.one2many('df.maintenance.subcontract.indicator','partner_id','Indicators'),
        'evaluation_supplier_ids': fields.function(_get_partner_indicators, type='one2many',
                                               obj='df.maintenance.subcontract.indicator',size=255, method=True),
        'contract_id':fields.many2one('df.contract','Contract'),
        'number': fields.related('contract_id', 'number',help="E-mail address of the supplier", string= 'Number', readonly=True),
        'filing_date': fields.related('contract_id', 'filing_date', string= 'Filing Date', type='date',readonly=True),
        'current_date': fields.related('contract_id', 'current_date', string= 'Current Date', type='date', readonly=True),    
        'state_contract': fields.related('contract_id', 'state', string= 'State', type='selection',selection=AVAILABLE_STATES, readonly=True),
        'work_order_evaluate_only_one':fields.function(_check_work_order_evaluate_only_one, type='boolean')
         
    }
    
    _constraints = [
        (_check_can_close, _msg_state,['state'])
    ]
    
    _defaults = {
                  'type_operation': 'internal',
                  
                 }     
    
df_maintenance_subcontract_work_order()

class df_maintenance_subcontract_indicator(osv.osv):
     _name = 'df.maintenance.subcontract.indicator'
    # _inherit = 'df.maintenance.work.order'
    
     def evalPartner(self, cr, uid, ids,context=None):
         return {'type':'ir.actions.act_window_close'}
        
#             partner_id = context and context.get('partner_id', False)
#             work_order_id = context and context.get('work_order_id', False)
#             start_date_eval = context and context.get('start_date_eval', False)
#             communication_eval = context and context.get('communication_eval', False)
#             logistic_eval = context and context.get('logistic_eval', False)
#             dexterity_eval = context and context.get('dexterity_eval', False)
#             res = {'partner_id':partner_id,'work_order_id':work_order_id,'start_date_eval':start_date_eval,
#                    'communication_eval':communication_eval,'logistic_eval':logistic_eval,
#                    'dexterity_eval':dexterity_eval}
#             id_subcontract = self.create(cr, uid,res,context)
            
            #message = _("Created '%s' from Work Order '%s', go to the Sales/Procurement menu to manage it.") % ('Contract', res['name'])
            #self.pool.get("df.maintenance.work.order").log(cr, uid, ids[0], message)                
#               
        
#             return {'type':'ir.actions.act_window_close'}   
     
     _columns = {
        'partner_id': fields.many2one('res.partner','Partner',readonly=True),
        'work_order_id': fields.many2one('df.maintenance.work.order','Work Order'),            
        'start_date_eval': fields.selection([('satisfactory', 'Satisfactory'), ('acceptable', 'Acceptable'),('unsatisfactory', 'Unsatisfactory')], 'Compliance Start Date', required=True),
        'communication_eval': fields.selection([('satisfactory', 'Satisfactory'), ('acceptable', 'Acceptable'),('unsatisfactory', 'Unsatisfactory')], 'Specialist/Client Communication', required=True),
        'logistic_eval': fields.selection([('satisfactory', 'Satisfactory'), ('acceptable', 'Acceptable'),('unsatisfactory', 'Unsatisfactory')], 'Securing the necessary logistics', required=True),
        'dexterity_eval': fields.selection([('satisfactory', 'Satisfactory'), ('acceptable', 'Acceptable'),('unsatisfactory', 'Unsatisfactory')], 'Dexterity in the execution of the tasks', required=True),       
        
    }
     
     _defaults = {
         'work_order_id': lambda self, cr, uid, context : context['work_order_id'] if context and 'work_order_id' in context else False,
         'partner_id': lambda self, cr, uid, context : context['partner_id'] if context and 'partner_id' in context else False,         
    }          

df_maintenance_subcontract_indicator()




