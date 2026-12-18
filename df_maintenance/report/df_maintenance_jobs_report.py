from osv import fields,osv
import tools

class df_maintenance_jobs_report(osv.osv):
    _name = "df.maintenance.jobs.report"
    _description = "Maintenance Expenses"
    _auto = False
    _columns = {
        'object_id': fields.many2one('df.maintenance.object', 
                                     'Maintenance Object', readonly=True, 
                                     select=True), 
        'object_category_id': fields.many2one('df.resource.category', 'Object category',
                            readonly=True, select=True),
        'responsible_employee_id':fields.many2one('hr.employee',
                                               'Assigned Employee'), 
        'company_id': fields.many2one('res.company', 'Company', readonly=True),
        'work_type': fields.selection([('preventive','Preventive'), 
                                       ('corrective','Corrective'), 
                                       ('support','Support'), 
                                       ('upgrade','Upgrade')],
                                      'Work type', readonly=True), 
        'product_amount': fields.float('Product Expenses', digits=(16, 2)), 
        'labor_amount': fields.float('Human Resources Expenses', digits=(16, 2)),  
        'total_amount': fields.float('Total Expenses Amount', digits=(16, 2)),
        'finished': fields.integer('Finished', readonly=True),
        'unfinished': fields.integer('Unfinished', readonly=True),
        'insolvable': fields.integer('Insolvable', readonly=True),
        'quantity': fields.integer('Job Quantity', readonly=True),
        'perc_expenses': fields.float('Expenses Percentage', digits=(16, 2)),
        'perc_quantity': fields.float('Job Percentage', digits=(16, 2)),
        'date': fields.date('Order Termination Date', readonly=True),
        'name': fields.char('Year',size=64,readonly=True),
        'day': fields.char('Day', size=128, readonly=True),
        'month':fields.selection([('01','January'), ('02','February'), ('03','March'), ('04','April'), ('05','May'), ('06','June'),
                          ('07','July'), ('08','August'), ('09','September'), ('10','October'), ('11','November'), ('12','December')],'Month',readonly=True)
    }
    _order = 'perc_expenses desc'
    def init(self, cr):
        tools.sql.drop_view_if_exists(cr, 'df_maintenance_jobs_report')
        cr.execute("""
            create or replace view df_maintenance_jobs_report as (
                select
                    min(ot.id) as id,
                    ott.object_id,
                    ot.responsible_employee_id,
                    ot.company_id,
                    ott.work_type,
                    r.category_tool_id as object_category_id,
                    sum(case when ott.completion='finished' then 1 else 0 end) as finished,
                    sum(case when ott.completion='unfinished' then 1 else 0 end) as unfinished,
                    sum(case when ott.completion='insolvable' then 1 else 0 end) as insolvable,
                    count(*)as quantity,
                    sum(ot.product_amount) as product_amount,
                    sum(ot.labor_amount) as labor_amount,
                    sum(ot.total_amount) as total_amount,
                    0 as perc_expenses,
                    0 as perc_quantity,
                    ot.date_end as date,
                    to_char(ot.date_end, 'YYYY') as name,
                    to_char(ot.date_end, 'MM') as month,
                    to_char(ot.date_end, 'YYYY-MM-DD') as day
                from  (df_work_order ot inner join df_maintenance_work_order ott on (ot.id=ott.work_order_id))
                    inner join df_maintenance_object o on (ott.object_id=o.id) inner join df_resource r on (o.resource2_id=r.id)
                where ott.state = 'closed'
                group by
                    ott.object_id,
                    ot.responsible_employee_id,
                    ot.company_id,
                    ott.work_type,
                    r.category_tool_id,
                    ot.date_end,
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
        
    def read_group(self, cr, uid, domain, fields, groupby, offset=0, limit=None, context=None, orderby=False):
        if len(groupby)<1:
            return super(df_maintenance_jobs_report, self).read_group(cr, uid, domain, fields, groupby, offset, limit, context, orderby)
        total_domain = self._get_filters_only(cr, uid, domain, fields, groupby, context);
        if 'user_domain' in context:
            total_domain.extend(context['user_domain'])
            domain.extend(context['user_domain'])
        query = self._where_calc(cr, uid, total_domain, context=context)
        from_clause, where_clause, where_clause_params = query.get_sql()
        where_clause = where_clause and ' WHERE ' + where_clause
        cr.execute('SELECT sum(total_amount), count(*) FROM %s %s' % (from_clause, where_clause), where_clause_params)
        expenses,quantity=cr.fetchone()
        orderby = orderby or ('total_amount DESC' if ('perc_expenses' in fields) else 'quantity DESC')  
        res = super(df_maintenance_jobs_report, self).read_group(cr, uid, domain, fields, groupby, offset, limit, context, orderby)
        for d in res:
            if 'total_amount' in d.keys() :
                if expenses != 0:
                    d['perc_expenses']= d['total_amount']*100/expenses
                else:
                    d['perc_expenses']= 0
            if 'quantity' in d.keys() :    
                if quantity != 0 and 'quantity' in d.keys() :
                    d['perc_quantity']= d['quantity']*100/quantity
                else:
                    d['perc_quantity']= 0
        return res
df_maintenance_jobs_report()