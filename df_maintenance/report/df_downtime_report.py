from osv import fields,osv
import tools

class df_downtime_report(osv.osv):
    _name = "df.downtime.report"
    _description = "Failures"
    _auto = False
    _columns = {
        'object_id': fields.many2one('df.maintenance.object', 
                                     'Maintenance Object', readonly=True, 
                                     select=True), 
        'object_category_id': fields.many2one('df.resource.category', 'Object category',
                            readonly=True, select=True),
        #'failure_type_id': fields.many2one('df.maintenance.failure.type', 
        #                           'Failure type'),   
        #'responsible_employee_id':fields.many2one('hr.employee',
        #                                       'Responsible Employee'), 
        'company_id': fields.many2one('res.company', 'Company', readonly=True),    
        'downtime': fields.float('Downtime', digits=(16, 2),readonly=True), 
        'perc': fields.float('Percentage', digits=(16, 2)),
        'date': fields.date('Failure Date', readonly=True),
        'name': fields.char('Year',size=64,readonly=True),
        'day': fields.char('Day', size=128, readonly=True),
        'month':fields.selection([('01','January'), ('02','February'), ('03','March'), ('04','April'), ('05','May'), ('06','June'),
                          ('07','July'), ('08','August'), ('09','September'), ('10','October'), ('11','November'), ('12','December')],'Month',readonly=True)
    }
    _order = 'downtime desc'
    def init(self, cr):
        tools.sql.drop_view_if_exists(cr, 'df_downtime_report')
        cr.execute("""
            create or replace view df_downtime_report as (
                select
                    min(ot.id) as id,
                    ott.object_id,
                    ot.company_id,
                    r.category_tool_id as object_category_id,
                    0 as perc,
                    ot.create_date as date,
                    to_char(ot.create_date, 'YYYY') as name,
                    to_char(ot.create_date, 'MM') as month,
                    to_char(ot.create_date, 'YYYY-MM-DD') as day,
                    sum(ott.downtime) as downtime
                from  (df_work_order ot inner join df_maintenance_work_order ott on (ot.id=ott.work_order_id))
                    inner join df_maintenance_object o on (ott.object_id=o.id) inner join df_resource r on (o.resource2_id=r.id)
                where ott.state = 'closed' and ott.downtime > 0
                group by
                    ott.object_id,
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
        #total_domain = self._get_filters_only(cr, uid, domain, fields, groupby, context);
        #total = self.search(cr, uid, total_domain, context=context, count=True)
        #res = super(df_downtime_report, self).read_group(cr, uid, domain, fields, groupby, offset, limit, context, orderby)
        #for d in res:
        #    if total != 0:
        #        d['perc']= d['downtime']*100/total
        #    else:
        #        d['perc']= 0
        #return res
        if len(groupby)<1:
            return super(df_downtime_report, self).read_group(cr, uid, domain, fields, groupby, offset, limit, context, orderby)
        total_domain = self._get_filters_only(cr, uid, domain, fields, groupby, context);
        if 'user_domain' in context:
            total_domain.extend(context['user_domain'])
            domain.extend(context['user_domain'])
        query = self._where_calc(cr, uid, total_domain, context=context)
        from_clause, where_clause, where_clause_params = query.get_sql()
        #where_clause = 'downtime >0'
        where_clause = where_clause and ' WHERE ' + where_clause
        cr.execute('SELECT sum(downtime), count(*) FROM %s %s' % (from_clause, where_clause), where_clause_params)
        downtime,quantity=cr.fetchone()
        #orderby = orderby or ('downtime DESC' if ('perc_expenses' in fields) else 'quantity DESC')  
        orderby = 'downtime DESC'
        res = super(df_downtime_report, self).read_group(cr, uid, domain, fields, groupby, offset, limit, context, orderby)
        for d in res:
            if 'downtime' in d.keys() :
                if downtime != 0:
                    d['perc']= d['downtime']*100/downtime
                else:
                    d['perc']= 0
        return res
df_downtime_report()