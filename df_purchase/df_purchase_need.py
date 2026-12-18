
from osv import fields, osv
import decimal_precision as dp 
import netsvc
import time
from tools.translate import _
from datetime import date, time, datetime, timedelta



class purchase_need(osv.osv):
    
    _table = 'purchase_need_line'
    _name = 'purchase.need.line'
    _inherit = 'purchase.order.line'

    def create(self, cr, uid, vals, context=None):
        seq = self.pool.get('ir.sequence').next_by_code(cr, uid, 'purchase.need')
        vals.update( { 'code_need': seq } )
        return super(purchase_need, self).create(cr, uid, vals, context=context)

    def _validity_date_progress(self, cursor, user, ids, name, arg, context=None):
    
        res = {}
        for purchase_need in self.browse(cursor, user, ids, context=context):
            date_planned = datetime.strptime(purchase_need.date_planned, '%Y-%m-%d')
            date_need_end = datetime.strptime(purchase_need.date_need_end, '%Y-%m-%d')
            today = datetime.today()
            total_days = date_need_end - date_planned
            init_date = today
            if today < date_planned:
                init_date = date_planned
            current_days = date_need_end - init_date
            current_days_number = current_days.days
            
            if current_days_number < 0:
                current_days_number = 0
            if total_days.days == 0:
                res[purchase_need.id] = 0;
            else:
                res[purchase_need.id] = current_days_number * 100 / total_days.days
            
        return res
    
    def _get_expired_date(self, cr, uid, ids, field_name, args, context=None):
        res = {}
        
        for purchase_need in self.browse(cr, uid, ids):
            
            state_id = purchase_need.state
            vdate = None
            
            if state_id == 'pending':
                vdate = datetime.strptime(purchase_need.date_need_end,'%Y-%m-%d')
                today = datetime.today()
                if vdate < today:
                    res[purchase_need.id] = 1
                else:
                    res[purchase_need.id] = 0
            else:
                res[purchase_need.id] = 0
        return res
    
    def _get_default_user(self, cr, uid, context=None):
        """Gives current user id
       :param context: if portal in context is false return false anyway
        """
        if context and context.get('portal', False):
            return False
        return uid
    
    def _get_default_department(self, cr, uid, context=None):
        """Gives current department thats belong user
       :param context: if portal in context is false return false anyway
        """
        if context and context.get('portal', False):
            return False
        
        return self.pool.get('res.users').browse(cr, uid, uid).context_department_id.id

        
    _columns = {
        

        'code_need': fields.char('Need Reference', size=64, select=True, help="Unique number of the purchase need, computed automatically when the purchase need is created.", states={'pending':[('readonly', True)], 'close':[('readonly', True)]}),
        'product_id': fields.many2one('product.product', 'Product', states={'pending':[('readonly', True)], 'close':[('readonly', True)]}),
        'date_planned':fields.date('Need Date', select=True, states={'pending':[('readonly', True)], 'close':[('readonly', True)]}, help="Date on which this document has been created."),
        'date_need_end':fields.date('Need Date End', select=True, states={'pending':[('readonly', True)], 'close':[('readonly', True)]}, help="Deadline for the need."),
        'partner_id':fields.many2one('res.partner', 'Supplier', domain=[('supplier','=',True)], states={'pending':[('readonly', True)], 'close':[('readonly', True)]}),
        'partner_address_id':fields.many2one('res.partner.address', 'Address Supplier', states={'pending':[('readonly', True)], 'close':[('readonly', True)]}),
        'order_id': fields.many2one('purchase.order', 'Order Reference', select=True, required=False, ondelete='cascade', states={'pending':[('readonly', True)], 'close':[('readonly', True)]}),
        'price_unit': fields.float('Unit Price', digits=(10, 2), required=False, states={'pending':[('readonly', True)], 'close':[('readonly', True)]}, digits_compute= dp.get_precision('Purchase Price')),
        'state': fields.selection([('draft', 'Draft'), ('open', 'Opened'),('pending', 'Pending'), ('close', 'Closed'),('step', 'Step'), ('cancel', 'Cancelled')], 'State', required=True, readonly=True,
                                  help='The \'Draft\' state is set automatically when purchase need in draft state. \
                                  \n* The \'Opened\' state is set automatically as open when purchase need in open state. \
                                  \n* The \'Pending\' state is set automatically as pending when purchase need in pending state. \
                                  \n* The \'Closed\' state is set automatically as closed when purchase need in closed state. \
                                  \n* The \'Cancelled\' state is set automatically when user cancel purchase order.'),
        'expired_date': fields.function(_get_expired_date, type='boolean', string='Expired', method=True),
        'validity_date_progress': fields.function(_validity_date_progress, string='Progress', type='float'),      
        'partner_ref': fields.char('Supplier Reference', size=64, states={'pending':[('readonly', True)], 'close':[('readonly', True)]}, help="Description of reference that has the potential supplier."),
        'user_id': fields.many2one('res.users', 'User', readonly=True, states={'pending':[('readonly', True)], 'close':[('readonly', True)]}),        
        'department_id': fields.many2one('hr.department', 'Departments', states={'pending':[('readonly', True)], 'close':[('readonly', True)]}), 
        'name': fields.char('Description', size=256, states={'pending':[('readonly', True)], 'close':[('readonly', True)]}),
        'product_qty': fields.float('Quantity', states={'pending':[('readonly', True)], 'close':[('readonly', True)]} ),
        'product_uom': fields.many2one('product.uom', 'Product UOM', states={'pending':[('readonly', True)], 'close':[('readonly', True)]}),
        'company_id': fields.many2one('res.company', 'Company', required=True, select=1, states={'pending':[('readonly', True)], 'close':[('readonly', True)]}), 
        'account_analytic_id':fields.many2one('account.analytic.account', 'Analytic Account', states={'pending':[('readonly', True)], 'close':[('readonly', True)]}),

    }
        
    _defaults = {
        'date_planned': fields.date.context_today,
        'code_need': False,
        'state': 'draft',
        'user_id': _get_default_user,
        'department_id': _get_default_department,
        'product_uom' : None,
        'company_id': lambda self,cr,uid,c: self.pool.get('res.company')._company_default_get(cr, uid, 'purchase.order', context=c),
    }

   
    def onchange_partner_id(self, cr, uid, ids, partner_id):
        """Gives current partner address thats belong partner
        :param partner_id: if partner_id is false return false anyway
        """
        partner = self.pool.get('res.partner')               
        if not partner_id:               
            return {'value': { 'partner_address_id': False, } }
               
        supplier_address = partner.address_get(cr, uid, [partner_id], ['default'])               
        supplier = partner.browse(cr, uid, partner_id)
               
        return { 'value': { 'partner_address_id': supplier_address['default'], } } 
    
    def onchange_product_id(self, cr, uid, ids, product_id, context = None):
        """Gives current product thats belong partner
        :param product_id: if product_id is false return empty dictionary anyway
        """
        res = {}
        if product_id:
            product_obj = self.pool.get('product.product').browse(cr, uid, product_id, context=context)  
            res['price_unit']= product_obj.standard_price
            res['name']= product_obj.name
            res['product_uom']= product_obj.uom_id.id
            
        return {'value': res }

    def onchange_date_need_end(self, cr, uid, ids, date_need_end, date_planned, context = None):
        """Checks that the date is less than the end date
        :param date_need_end: if date_need_end is false do nothing
        :param date_planned: if date_planned is false do nothing
        """
        
        res_users_obj = self.pool.get('res.users')
        user = res_users_obj.browse(cr, uid, uid, context=context)
        
        if not context:
            context = {}
            context.update({'lang':user.context_lang})
        
        if date_need_end and date_planned:
            if date_planned > date_need_end:
                raise osv.except_osv(_('Warning'), _('The date need must be less than the date need end.')) 
    
    def purchase_cancel_draft(self, cr, uid, ids, *args):        
        """Modify the need to draft state, eliminates the workflow 
        and starts a new one"""
        if not len(ids):
            return False
           
        self.write(cr, uid, ids, {'state':'draft', } )           
        wf_service = netsvc.LocalService("workflow")
        
        for p_id in ids:           
            # Deleting the existing instance of workflow for PO
            wf_service.trg_delete(uid, 'purchase.need.line', p_id, cr)
            wf_service.trg_create(uid, 'purchase.need.line', p_id, cr)
               
            for (id,code_need) in self.name_get(cr, uid, ids):               
                message = _("Purchase need ") + code_need+ _(" has been set in draft state.")                   
                self.log(cr, uid, id, message)
        
        return True
    
    def unlink(self, cr, uid, ids, context=None):
        """Eliminates the current need if this is in draft state or cancelled"""
        stat = self.read(cr, uid, ids, ['state'], context=context)
        unlink_ids = []
        for t in stat:
            if t['state'] in ('draft','cancel'):
                unlink_ids.append(t['id'])
            else:
                raise osv.except_osv(_('Invalid action !'), _('In order to delete a need line, you must first cancel it to delete.'))
        
        return osv.osv.unlink(self, cr, uid, unlink_ids, context=context)
    

    def _check_date_range(self, cr, uid, ids, context = None):
        """Checks that the date is less than the end date"""
        for date in self.browse(cr, uid, ids, context=context):             
            if date.date_need_end and date.date_planned:
                if date.date_planned > date.date_need_end:
                    return False                                             
                return True
            return False  
        
    def _check_quantity(self, cr, uid, ids, context=None):
        need_obj = self.browse(cr, uid, ids[0], context)
        if need_obj.product_qty < 9999999999999:
            return True
        else:
            return False  
        
    def _check_quantity_cero(self, cr, uid, ids, context=None):
        need_obj = self.browse(cr, uid, ids[0], context)
        if need_obj.product_qty != 0:
            return True
        else:
            return False   
        
    def _check_price(self, cr, uid, ids, context=None):
        need_obj = self.browse(cr, uid, ids[0], context)
        if need_obj.price_unit < 999999999999.99:
            return True
        else:
            return False  
        
    def name_get(self, cr, uid, ids, context=None):
        if not ids:
            return []
        result = []
        for need in self.browse(cr, uid, ids, context=context):
            if need.company_id or need.account_analytic_id:
                result.append((need.id, (need.code_need or '')+' - '+(need.name or '')+' - '+(need.company_id.name or '' )+' - '+(need.account_analytic_id.name or '')))
            else:
                result.append((need.id, (need.code_need or '')+'- '+(need.name or '')))
        return result
    
    _constraints = [
        (_check_date_range, _('Error! The date need must be less than the date need end.'), ['date_need_end', 'date_planned']),
        (_check_quantity, _("Error! The quantity of product in the line can not be a big number"), ['product_qty']),
        (_check_quantity_cero, _("Error! The quantity of product in the line can not be zero"), ['product_qty']),
        (_check_price, _("Error! The price of the product in the line can not be a big number"), ['price_unit']),
#        (_check_price_cero, _("Error! The price of the product in the line can not be zero"), ['price_unit']),
    
    ]    

purchase_need()


class purchase_product(osv.osv):   
    
    _inherit = 'product.product'

    _defaults = {
        'name': lambda self, cr, uid, context : context['name'] if context and 'name' in context else None,
        'standard_price': lambda self, cr, uid, context : context['price_unit'] if context and 'price_unit' in context else None,
        'uom_id': lambda self, cr, uid, context : context['product_uom'] if context and 'product_uom' in context else None,
    }

purchase_product()

class purchase_supplier(osv.osv):   
    
    _inherit = 'res.partner'

    _defaults = {
        'name': lambda self, cr, uid, context : context['partner_ref'] if context and 'partner_ref' in context else None,
    }

purchase_supplier()



