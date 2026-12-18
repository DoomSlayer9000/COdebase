from osv import osv, fields
from tools.translate import _
import re

class df_resource_category(osv.osv):
    _name = "df.resource.category"
    _description = "Resource category"
    _inherit = 'df.resource.category'

    _columns = {
        'failure_type_ids': fields.one2many('df.maintenance.failure.type', 
                                            'object_category_id', 'Failure types')
        }
    
df_resource_category()

class df_maintenance_object(osv.osv):
    _name = "df.maintenance.object"
    _description = "Maintenance Object"
    _inherits = {"df.resource": "resource2_id"}
    _rec_name = 'code'

    def name_get(self, cr, uid, ids, context=None):
        if not ids:
            return []
        context = context or {} 
        reads = self.browse(cr, uid, ids, context=context)
        res = [(record.id, '[%s] %s' % (record.code, 
                record.resource2_id.name)) for record in reads]
        return res
    
    def name_search(self, cr, user, name='', args=None, operator='ilike', context=None, limit=100):
       if not args:
           args = []
       if name:
           ids = self.search(cr, user, [('code','=',name)]+ args, limit=limit, context=context)
           if not ids:
               ids = self.search(cr, user, [('resource2_id','=',name)]+ args, limit=limit, context=context)
           if not ids:
               # Do not merge the 2 next lines into one single search, SQL search performance would be abysmal
               # on a database with thousands of matching products, due to the huge merge+unique needed for the
               # OR operator (and given the fact that the 'name' lookup results come from the ir.translation table
               # Performing a quick memory merge of ids in Python will give much better performance
               ids = set()
               ids.update(self.search(cr, user, args + [('resource2_id',operator,name)], limit=limit, context=context))
               if len(ids) < limit:
                   # we may underrun the limit because of dupes in the results, that's fine
                   ids.update(self.search(cr, user, args + [('name',operator,name)], limit=(limit-len(ids)), context=context))
               ids = list(ids)
           if not ids:
               ptrn = re.compile('(\[(.*?)\])')
               res = ptrn.search(name)
               if res:
                   ids = self.search(cr, user, [('resource2_id','=', res.group(2))] + args, limit=limit, context=context)
       else:
           ids = self.search(cr, user, args, limit=limit, context=context)
       result = self.name_get(cr, user, ids, context=context)
       return result
    
    def _check_purchase_starting_date(self, cr, uid, ids, context=None):
        context= context or {};
        for object in self.read(cr, uid, ids, ['purchase_date', 'starting_date'],
                               context=context):
            if object['purchase_date'] and object['starting_date']:
                if object['purchase_date'] > object['starting_date']:
                    return False
        return True

    def _msg_purchase_starting_date(self, cr, uid, ids, context=None):
        raise osv.except_osv('Error :', _('The starting date cannot be earlier to purchase date.'))

    _columns = {
        'resource2_id': fields.many2one('df.resource', 'Resource', 
                       required=True, ondelete='cascade'),
        'code': fields.char('Code', size=16, required=True, readonly=True),
        'description': fields.char('Description', size=255),
        'active': fields.boolean('Active'),        
        'model': fields.char('Model', size=20),
        'serial_number': fields.char('Serial number', size=20),        
        'partner_id': fields.many2one('res.partner', string='Supplier'),
        'purchase_value': fields.float(string='Purchase value'),
        'purchase_date': fields.date(string='Purchase Date'),
        'starting_date': fields.date('Starting date'),       
        'warranty': fields.integer(string='Warranty period', help="The period of warrany expresed in the number of months."),
        'comments': fields.text('Comments'),
        'attribute_ids': fields.one2many('df.maintenance.object.attribute',
                                         'object_id', 'Attributes'),
        'product_ids': fields.one2many('df.maintenance.object.product', 
                                       'object_id', 'Spare parts')
    }
    _defaults = {
        'active' : True,
    }

    _sql_constraints = [('resource_id_uniq','unique(resource2_id)', 
                         'The resource must be associated with only one maintenance object.'),
                        ('code_id_uniq','unique(code)', 
                         'The code of the maintenance object must be unique.')]
    
    _constraints = [(_check_purchase_starting_date, _msg_purchase_starting_date, 
                     ['purchase_date', 'starting_date'])]
    
    
    
    def onchange_resource_id(self, cr, uid, ids, resource_id, context=None):
        if resource_id:
            resource = self.pool.get('df.resource').browse(cr, uid,resource_id,  
                                                           context=context)
            return {'value': {
                          'code': resource.code,
                          'company_id': resource.company_id.id,
                          'local_id': resource.local_id.id,
                          'trade_mark': resource.trade_mark,
                          'fabrication_year': resource.fabrication_year,
                          'category_tool_id': resource.category_tool_id.id,
                          'department_id': resource.department_id.id
                          }
                    }    

df_maintenance_object()

class df_maintenance_object_attribute(osv.osv):
    _name = "df.maintenance.object.attribute"
    _description = "Maintenance object attributes"
    _columns = {
        'name' : fields.char('Attribute', size=64, required=True),
        'value' : fields.char('Value', size=64, required=True),
        'object_id': fields.many2one('df.maintenance.object', 
                                     'Maintenance object', 
                                     ondelete='cascade', 
                                     required=True),
    }
    _sql_constraints = [('attribute_uniq','unique(object_id, name)', 
                         'The attribute of the maintenance object must be unique.')]
    
df_maintenance_object_attribute()

class df_maintenance_object_product(osv.osv):
    _name = "df.maintenance.object.product"
    _description = "Maintenance object products"
    _columns = {
        'product_id': fields.many2one('product.product', 'Product', 
                                      required=True),
        'product_qty': fields.float('Product Qty', required=True),
        'uom_id': fields.many2one('product.uom', 'Product UOM', required=True),
        'object_id': fields.many2one('df.maintenance.object', 
                                     'Maintenance object', ondelete='cascade', 
                                     required=True),
    }

    _defaults = {
        'product_qty': 1.0,
    }
    
    _sql_constraints = [('product_uniq','unique(object_id, product_id)', 
                         'The product of the maintenance object must be unique.')]

    def onchange_product_id(self, cr, uid, ids, product_id, context=None):
        if product_id:
            product = self.pool.get('product.product').browse(cr, uid, 
                                                              product_id, 
                                                              context=context)
            return {'value': {'uom_id': product.uom_id.id}}
        
df_maintenance_object_product()