from osv import fields,osv
import tools

class df_failure_report(osv.osv):
    _name = "df.failure.report"
    _description = "Failures"
    _auto = False
    _columns = {
        'object_id': fields.many2one('df.maintenance.object', 
                                     'Maintenance Object', readonly=True, 
                                     select=True), 
        'object_category_id': fields.many2one('df.resource.category', 'Object category',
                            readonly=True, select=True),
        'failure_type_id': fields.many2one('df.maintenance.failure.type', 
                                   'Failure type'),   
        'responsible_employee_id':fields.many2one('hr.employee',
                                               'Responsible Employee'), 
        'company_id': fields.many2one('res.company', 'Company', readonly=True),    
        'qty': fields.integer('Quantity', readonly=True), 
        'perc': fields.float('Percentage', digits=(16, 2)),
        'date': fields.date('Failure Date', readonly=True),
        'name': fields.char('Year',size=64,readonly=True),
        'day': fields.char('Day', size=128, readonly=True),
        'month':fields.selection([('01','January'), ('02','February'), ('03','March'), ('04','April'), ('05','May'), ('06','June'),
                          ('07','July'), ('08','August'), ('09','September'), ('10','October'), ('11','November'), ('12','December')],'Month',readonly=True)
    }
    _order = 'qty desc'
    def init(self, cr):
        tools.sql.drop_view_if_exists(cr, 'df_failure_report')
        cr.execute("""
            create or replace view df_failure_report as (
                select
                    min(ot.id) as id,
                    ott.object_id,
                    ott.failure_type_id,
                    ot.responsible_employee_id,
                    ot.company_id,
                    r.category_tool_id as object_category_id,
                    0 as perc,
                    ot.create_date as date,
                    to_char(ot.create_date, 'YYYY') as name,
                    to_char(ot.create_date, 'MM') as month,
                    to_char(ot.create_date, 'YYYY-MM-DD') as day,
                    count(*) as qty
                from  (df_work_order ot inner join df_maintenance_work_order ott on (ot.id=ott.work_order_id))
                    inner join df_maintenance_object o on (ott.object_id=o.id) inner join df_resource r on (o.resource2_id=r.id)
                where ott.failure_type_id is not null and ott.state = 'closed'
                group by
                    ott.object_id,
                    ott.failure_type_id,
                    ot.responsible_employee_id,
                    ot.company_id,
                    r.category_tool_id,
                    ot.create_date,
                    to_char(ot.create_date, 'YYYY'),
                    to_char(ot.create_date, 'MM'),
                    to_char(ot.create_date, 'YYYY-MM-DD')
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
        total_domain = self._get_filters_only(cr, uid, domain, fields, groupby, context);
        total = self.search(cr, uid, total_domain, context=context, count=True)
        res = super(df_failure_report, self).read_group(cr, uid, domain, fields, groupby, offset, limit, context, orderby)
        for d in res:
            if total != 0:
                d['perc']= d['qty']*100/total
            else:
                d['perc']= 0
        return res
df_failure_report()


class df_failure_cause_report(osv.osv):
    _name = "df.failure.cause.report"
    _description = "Failures Causes"
    _auto = False
    _columns = {
        'object_id': fields.many2one('df.maintenance.object', 
                                     'Maintenance Object', readonly=True, 
                                     select=True), 
        'object_category_id': fields.many2one('df.resource.category', 'Object category',
                            readonly=True, select=True),
        'failure_cause_id': fields.many2one('df.maintenance.failure.cause', 
                                            'Failure cause'),   
        'company_id': fields.many2one('res.company', 'Company', readonly=True),    
        'qty': fields.integer('Quantity', readonly=True), 
        'perc': fields.float('Percentage', digits=(16, 2)),
        'date': fields.date('Failure Date', readonly=True),
        'name': fields.char('Year',size=64,readonly=True),
        'day': fields.char('Day', size=128, readonly=True),
        'month':fields.selection([('01','January'), ('02','February'), ('03','March'), ('04','April'), ('05','May'), ('06','June'),
                          ('07','July'), ('08','August'), ('09','September'), ('10','October'), ('11','November'), ('12','December')],'Month',readonly=True)
    }
    _order = 'qty desc'
    def init(self, cr):
        tools.sql.drop_view_if_exists(cr, 'df_failure_cause_report')
        cr.execute("""
            create or replace view df_failure_cause_report as (
                select
                    min(ot.id) as id,
                    ott.object_id,
                    ott.failure_cause_id,
                    ot.company_id,
                    r.category_tool_id as object_category_id,
                    0 as perc,
                    ot.create_date as date,
                    to_char(ot.create_date, 'YYYY') as name,
                    to_char(ot.create_date, 'MM') as month,
                    to_char(ot.create_date, 'YYYY-MM-DD') as day,
                    count(*) as qty
                from  (df_work_order ot inner join df_maintenance_work_order ott on (ot.id=ott.work_order_id))
                    inner join df_maintenance_object o on (ott.object_id=o.id) inner join df_resource r on (o.resource2_id=r.id)
                where ott.failure_cause_id is not null and ott.state = 'closed'
                group by
                    ott.object_id,
                    ott.failure_cause_id,
                    ot.company_id,
                    r.category_tool_id,
                    ot.create_date,
                    to_char(ot.create_date, 'YYYY'),
                    to_char(ot.create_date, 'MM'),
                    to_char(ot.create_date, 'YYYY-MM-DD')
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
        total_domain = self._get_filters_only(cr, uid, domain, fields, groupby, context);
        total = self.search(cr, uid, total_domain, context=context, count=True)
        res = super(df_failure_cause_report, self).read_group(cr, uid, domain, fields, groupby, offset, limit, context, orderby)
        for d in res:
            if total != 0:
                d['perc']= d['qty']*100/total
            else:
                d['perc']= 0
        return res
df_failure_cause_report()