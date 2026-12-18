from osv import fields,osv
import tools

class df_materials_usage_report(osv.osv):
    _name = "df.materials.usage.report"
    _description = "Materials Usage"
    _auto = False
    _columns = {
        'object_id': fields.many2one('df.maintenance.object', 
                                     'Maintenance Object', readonly=True, 
                                     select=True), 
        'object_category_id': fields.many2one('df.resource.category', 'Object category',
                            readonly=True, select=True),
        'responsible_employee_id':fields.many2one('hr.employee',
                                               'Assigned Employee'),
        'product_id':fields.many2one('product.product',
                                               'Product', readonly=True, select=True),
        'company_id': fields.many2one('res.company', 'Company', readonly=True),
        'work_type': fields.selection([('preventive','Preventive'), 
                                       ('corrective','Corrective'), 
                                       ('support','Support'), 
                                       ('upgrade','Upgrade')],
                                      'Work type', readonly=True), 
        'order_id':fields.many2one('df.work.order', 'Work Order', readonly=True),
        'product_qty': fields.float('Product Qty', digits=(10,2), required=True),
        'amount':fields.float('Amount',digits=(10,2),required=True),
        'product_uom': fields.many2one('product.uom', 'Product UOM', 
                                       required=True),
        'start_date': fields.date('Order Start Date', readonly=True),
        'end_date': fields.date('Order Termination Date', readonly=True),
        'name': fields.char('Year',size=64,readonly=True),
        'day': fields.char('Day', size=128, readonly=True),
        'month':fields.selection([('01','January'), ('02','February'), ('03','March'), ('04','April'), ('05','May'), ('06','June'),
                          ('07','July'), ('08','August'), ('09','September'), ('10','October'), ('11','November'), ('12','December')],'Month',readonly=True)
    }
    _order = 'product_qty'
    def init(self, cr):
        tools.sql.drop_view_if_exists(cr, 'df_materials_usage_report')
        cr.execute("""
            create or replace view df_materials_usage_report as (
                select
                    min(otp.id) as id,
                    otp.order_id,
                    ott.object_id,
                    ot.responsible_employee_id,
                    ot.company_id,
                    otp.product_id,
                    otp.product_uom,
                    ott.work_type,
                    r.category_tool_id as object_category_id,
                    sum(otp.product_qty) as product_qty,
                    sum(otp.amount) as amount,
                    ot.date_end as end_date,
                    ot.date_start as start_date,
                    to_char(ot.date_end, 'YYYY') as name,
                    to_char(ot.date_end, 'MM') as month,
                    to_char(ot.date_end, 'YYYY-MM-DD') as day
                from  df_work_order ot inner join df_maintenance_work_order ott on (ot.id=ott.work_order_id) 
                      inner join df_maintenance_object o on (ott.object_id=o.id) inner join df_resource r on (o.resource2_id=r.id) inner join df_work_order_product otp on (ot.id=otp.order_id)
                where ott.state = 'closed'
                group by
                    otp.order_id,
                    ott.object_id,
                    ot.responsible_employee_id,
                    ot.company_id,
                    ott.work_type,
                    r.category_tool_id,
                    otp.product_id,
                    otp.product_uom,
                    ot.date_end,
                    ot.date_start,
                    to_char(ot.date_end, 'YYYY'),
                    to_char(ot.date_end, 'MM'),
                    to_char(ot.date_end, 'YYYY-MM-DD')
            )
        """)
        
    def _get_filters_only(self, cr, uid, domain, fields, groupby, context=None):
        filters_domain = domain[:]
        for item in context['groups_on']:
          if item not in groupby:
              filter_to_delete = []
              for filter in filters_domain:
                  if filter[0]== item:
                    filter_to_delete = filter
                    break
              filters_domain.remove(filter_to_delete)
        return filters_domain
        
    """def read_group(self, cr, uid, domain, fields, groupby, offset=0, limit=None, context=None, orderby=False):
       if len(groupby)>=1 and groupby[0]!='product_id':
            groupby.insert(0,'product_id')
       if 'product_id' not in context['group_by']:
            context['group_by'].insert(0,'product_id')
       if 'product_id' not in fields:
            fields.insert(0,'product_id')
       return super(df_materials_usage_report, self).read_group(cr, uid, domain, fields, groupby, offset, limit, context, orderby)"""
df_materials_usage_report()