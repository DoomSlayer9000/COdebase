from openerp.osv import fields, osv
import time

class df_asset_sub_ledger_reports(osv.osv_memory):
    _name = "df_asset.sub.ledger.reports"
    _description = "Asset Sub-ledger Reports"

    _columns = {
            'reports': fields.many2one('account.asset.category', 'Reports', required=False),
            'groups': fields.selection([('01', 'Building and construction'),
                                         ('02', 'Machine, equipment and transport'),
                                         ('03', 'Furniture and other objects'),
                                         ('04', 'Animals for work and productive use'),
                                         ('05', 'Permanent plantations'),
                                         ('06', 'Others')
                                        ], 'Groups'),
            'filter_cmp': fields.selection([('filter_no', 'No Filters'),
                                            ('filter_area', 'Area'),
                                            ('filter_category', 'Category'),
                                            ('filter_period', 'Periods'),
                                            ('filter_both','All filters')],
                                             "Filter by", required=True),
            'area': fields.many2one('df.resp.area', 'Area of responsibility'),
            'category_id': fields.many2one('account.asset.category', 'Asset category', domain="[('internal_type', '!=', 'view')]"),
            'period_start': fields.many2one('account.period', 'Period start'),
            'period_end': fields.many2one('account.period', 'Period end'),
            'fiscal_year_id': fields.many2one('account.fiscalyear', string='Fiscal Year')
        }

    def _get_fiscal_year(self, cr, uid, context=None):
        now = time.strftime('%Y-%m-%d')
        fiscal_years = self.pool.get('account.fiscalyear').search(cr, uid, [('date_start', '<', now), ('date_stop', '>', now)], limit=1 )
        return fiscal_years and fiscal_years[0] or False

    _defaults = {
        'fiscal_year_id': _get_fiscal_year,
        'filter_cmp': 'filter_no'
    }

    def onchange_groups(self, cr, uid, ids, group, context=None):
        res = {'value': {}}
        asset_category_pool = self.pool.get('account.asset.category')
        category_ids = asset_category_pool.search(cr, uid,[('groups','=',group)])
        if category_ids:
            category_list = [(False, '')]
            for cat_id in category_ids:
                name_cat = asset_category_pool.read(cr, uid, cat_id, ['name'], context)['name']
                category_list.append((cat_id, name_cat))
            res['value']['category_id'] = category_list

        return res

    def onchange_filter(self, cr, uid, ids, filter, fiscal_year_id=False, area=False, category_id=False, context=None):
        res = {'value': {}}
        if filter == 'filter_no':
            res['value'] = {'period_start': False, 'period_end': False, 'area': False, 'category_id': False}
        if filter == 'filter_area':
            res['value'] = {'period_start': False, 'period_end': False, 'category_id': False}
        if filter == 'filter_category':
            res['value'] = {'period_start': False, 'period_end': False, 'area': False}
        if filter in ('filter_period', 'filter_both') and fiscal_year_id:
            start_period = end_period = False
            cr.execute('''
                SELECT * FROM (SELECT p.id
                               FROM account_period p
                               LEFT JOIN account_fiscalyear f ON (p.fiscalyear_id = f.id)
                               WHERE f.id = %s
                               AND p.special = false
                               ORDER BY p.date_start ASC, p.special ASC
                               LIMIT 1) AS period_start
                UNION ALL
                SELECT * FROM (SELECT p.id
                               FROM account_period p
                               LEFT JOIN account_fiscalyear f ON (p.fiscalyear_id = f.id)
                               WHERE f.id = %s
                               AND p.date_start < NOW()
                               AND p.special = false
                               ORDER BY p.date_stop DESC
                               LIMIT 1) AS period_stop''', (fiscal_year_id, fiscal_year_id))
            periods = [i[0] for i in cr.fetchall()]
            if periods and len(periods) > 1:
                start_period = periods[0]
                end_period = periods[1]
            if area and filter == 'filter_period':
                area = False

            res['value'] = {'period_start': start_period,
                            'period_end': end_period,
                            'area': area if filter == 'filter_both' else False,
                            'category_id': category_id if filter == 'filter_both' else False}
        # print res
        return res

    def print_report(self, cr, uid, ids, data, context=None):
        # print data
        var= self.browse(cr,uid,ids[0],context=context)
        # datas= self.read(cr,uid,ids,context=context)

        return {'type': 'ir.actions.report.xml', 'report_name': 'sub_ledger_report'}


df_asset_sub_ledger_reports()
