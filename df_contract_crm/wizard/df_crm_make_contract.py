from osv import fields, osv
from tools.translate import _
from datetime import date, time, datetime, timedelta

class crm_make_contract(osv.osv_memory):
    """ Make contract for crm """
    
    _name = "df.crm.make.contract"
    _description = "Make Contract"
    
    
    def makeContract(self, cr, uid, ids, context=None):
        
        res_users_obj = self.pool.get('res.users')
        user = res_users_obj.browse(cr, uid, uid, context=context)
         
        if not context:
            context = {}
            context.update({'lang':user.context_lang})
        
       
        contract_obj = self.pool.get('df.contract')
        res_partner_model = self.pool.get("res.partner")
        
        crm_obj = self.pool.get("crm.lead")
        
        make = self.browse(cr, uid, ids[0])
        
        
        parent_contract = make.parent_contract
        contract_type = make.contract_type
        number = make.contract_number
        partner = make.partner_id.id        
        partner_obj = res_partner_model.browse(cr, uid, partner, context)
        
        partner_address = partner_obj.address[0].id
        
        
        
        oportunity = crm_obj.browse(cr, uid, make.oportunity_id)
        
        res = {
                'partner_id': partner,
                'partner_address_id': partner_address,
#                'partner_address_id':oportunity.partner_address_id.id,
                'name': oportunity.name,
                'origin': _('Opportunity: %s') % str(oportunity.name),
                'number': number,
                'type': contract_type,                
                'pricelist_id': partner_obj.property_product_pricelist.id,
                'supplement_validity': False,
                'supplement_amount': 'execution',
                'filing_date': date.today().strftime("%Y-%m-%d"),
                'validity_date': (date.today()+timedelta(365)).strftime('%Y-%m-%d'),
                'user_id': uid,
                'sales': True,
                'purchases': False,
                'state': 'draft',
                'crm_oportunity_id': oportunity.id,
                'company_id':oportunity.company_id.id,
            }
        
        if contract_type == 'supplement':
            
            if not parent_contract:
                raise osv.except_osv(_("Error"),_("Invalid parent contract selected"))
            else:
                start_date = datetime.strptime(parent_contract.filing_date, '%Y-%m-%d')
                end_date = datetime.strptime(parent_contract.current_date, '%Y-%m-%d')
                if datetime.today() > start_date:
                    start_date = datetime.today()
                
                res.update({
                            'parent_id': parent_contract.id,
                            'filing_date': start_date.strftime('%Y-%m-%d'),
                            'validity_date':end_date.strftime('%Y-%m-%d')})
        
        contract_id = contract_obj.create(cr, uid, res, context=context)
        
        if not contract_id:
            return {'type': 'ir.actions.act_window_close'}
        else:
            
            data = context and context.get('active_ids', []) or []
            
            crm_obj.case_close(cr,uid,data)
            
            parent_types = []
            
            if contract_type == "contract":
                parent_types = ['fcontract']
            elif contract_type == 'supplement':
                parent_types = ['fcontract','contract']
            
            name_contract = _("%s" % ({'contract':'Contract','fcontract':'Frame Contract','supplement':'Supplement'}.get(contract_type,'Contract')))
               
            message = _("Created '%s' from Opportunity '%s', go to the Procurement menu to manage it.") % (name_contract, res['name'])
            self.pool.get("crm.lead").log(cr, uid, oportunity.id, message)
                
#               
        
        return {'type':'ir.actions.act_window_close'}
                
#            return {
#                    'name':_("%s" % ({'contract':'Contract','fcontract':'Frame Contract','supplement':'Supplement'}.get(contract_type,'Contract'))),
#                    'context':str({'type':contract_type,'csales':True,'parent_types': parent_types}),
#                    'domain': str([('type','=',contract_type),('sales','=',True)]),
#                    'view_type': 'form',
#                    'view_mode': 'form',
#                    'res_model': 'df.contract',
#                    'view_id': False,
#                    'type': 'ir.actions.act_window',
#                    'res_id': contract_id
#                }
    
    _columns = {
        'oportunity_id': fields.integer('Oportunity Id'),
        'contract_type': fields.selection([('fcontract', 'Frame Contract'), ('contract', 'Contract'), ('supplement', 'Supplement') ], 'Contract Type', help="Type is used to separate diferent types of contract",required=True),
        'parent_contract': fields.many2one('df.contract', 'Parent Contract'),
        'contract_number':fields.integer("Contract Number"),
        'partner_id': fields.many2one("res.partner","Customer",domain="[('customer','=',True)]",required=True),
        'partner_address_id' : fields.many2one('res.partner.address', 'Contact', domain="[('partner_id','=',partner_id)]"),
        'close': fields.boolean('Close Opportunity', help='Check this to close the opportunity after having created the sale order.'),
    }
    
    def onchange_partner(self, cr, uid, ids, partner_id, context=None):
        res = {'value':{}}
        
        if partner_id:
            partner = self.pool.get("res.partner").browse(cr, uid, partner_id)
            if partner.address:
                address = partner.address[0]
                if address:
                    res['value'].update({'partner_address_id': address.id})
        return res
    
    def _default_partner_id(self, cr,uid, context):
        crm_lead_obj = self.pool.get("crm.lead")
        if 'oportunity_id' in context:
            oportunity = crm_lead_obj.browse(cr,uid,context['oportunity_id'])
            partner = oportunity.partner_id
            if partner:
                return partner.id
            else:
                return False
        else:
            return False
    
    _defaults = {
         'oportunity_id': lambda self, cr, uid, context : context['oportunity_id'] if context and 'oportunity_id' in context else False,
         'partner_id': _default_partner_id
    }

crm_make_contract()

class df_contract_crm_contract_extend(osv.osv):
    _name = "df.contract"
    _inherit = "df.contract"
    
    _columns = {
        'crm_oportunity_id': fields.many2one('crm.lead', 'Oportunity', select=1),
    }

df_contract_crm_contract_extend()


class df_contract_crm_extend(osv.osv):
    _name = "crm.lead"
    _inherit = "crm.lead"
    
    
    def _refs(self, cr, uid, ids, field='', arg=None, context=None):
        res = {}
        if context is None:
            context = {}
            
        contract_obj = self.pool.get('df.contract')

        for id in ids:
            res[id] = contract_obj.search_count(cr, uid, [('crm_oportunity_id', '=', id)], context=context) > 0
        return res
    
    _columns = {
            "contract_ids": fields.one2many("df.contract", "crm_oportunity_id", "Purchase Offers"),
            'contract_ref': fields.function(_refs, string='Contract Reference', type='boolean')
    }
    

df_contract_crm_extend()
