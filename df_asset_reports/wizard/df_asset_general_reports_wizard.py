from osv import fields, osv
from openerp.tools.translate import _
import time


class df_asset_general_reports(osv.osv_memory):
    _name = "df_asset.general.reports"
    _description = "Asset General Reports"

    _columns = {
        'reports': fields.selection([('01', 'Fully Depreciated Assets'),
                                         ('02', 'Assets by responsibility area'),
                                         ('03', 'Reports of High and Low'),
                                         ('04', 'Assets Transfers'),
                                         ('05', 'Reevaluation'),
                                         ('06', 'General Reparation'),
                                         ('07', 'Listed Inventory Number'),
                                         ('08', 'Account Balances - subaccount'),
                                         ('09', 'Register the depreciation monthly'),
                                        ], 'Reports'),
        'filter_cmp': fields.selection([('filter_no', 'No Filters'),
                                            ('filter_area', 'Area'),
                                            ('filter_category', 'Category'),
                                            ('filter_period', 'Periods'),
                                            ('filter_asset', 'Asset'),
                                            ('filter_asset_module', 'Asset Module'),
                                            ('filter_both','All filters')],
                                            "Filter by", required=True),
        'area': fields.many2one('df.resp.area', 'Area of responsibility'),
        'category_id': fields.many2one('account.asset.category', 'Asset category', domain="[('internal_type', '!=', 'view')]"),
        'period_start': fields.many2one('account.period', 'Period start'),
        'period_end': fields.many2one('account.period', 'Period end'),
        'fiscal_year_id': fields.many2one('account.fiscalyear', string='Fiscal Year'),
        'asset_report': fields.many2one('account.asset.asset', 'Asset'),
        'asset_module_report': fields.many2one('df.asset.module', 'Asset Module'),
    }
    
    def _get_fiscal_year(self, cr, uid, context=None):
        now = time.strftime('%Y-%m-%d')
        fiscal_years = self.pool.get('account.fiscalyear').search(cr, uid, [('date_start', '<', now), ('date_stop', '>', now)], limit=1 )
        return fiscal_years and fiscal_years[0] or False

    _defaults = {
        'fiscal_year_id': _get_fiscal_year,
        'filter_cmp': 'filter_no',        
    }

    def onchange_report(self, cr, uid, ids, report, context=None):
        res = {'value': {'enabled': 1}}
        msg_no_filter = 'No Filters'
        msg_all_filter = 'All filters'
        msg_area = 'Area'
        msg_category = 'Category'
        msg_period = 'Periods'
        msg_asset = 'Asset'
        msg_asset_module = 'Asset Module'
#        res['value']['fiscal_year_id']=False
#        res['value']['category_id']=False
#        res['value']['area']=False
        if report == '02':
           res['value']['filter_cmp'] = [('filter_no', _('No Filters'), True), ('filter_area', _(msg_area), False)]
        elif report == '08':
            res['value']['filter_cmp'] = [('filter_no', _('No Filters'), True)]
        elif report=='09':
            res['value']['filter_cmp'] = [('filter_no', _('No Filters'), True), ('filter_asset', _(msg_asset), False), ('filter_asset_module', _(msg_asset_module), False)]
        else:
            res['value']['filter_cmp'] = [('filter_no', _(msg_no_filter), True),
                                            ('filter_area', _(msg_area), False),
                                            ('filter_category', _(msg_category), False),
                                            ('filter_period', _(msg_period), False),
                                            ('filter_both', _(msg_all_filter), False)]
       


        
        return res
    def onchange_filter(self, cr, uid, ids, filter, fiscal_year_id=False, area=False, category_id=False, context=None):
        res = {'value': {}}
        if filter == 'filter_no':
            res['value'] = {'period_start': False, 'period_end': False, 'area': False, 'category_id': False}
        if filter == 'filter_area':
            res['value'] = {'period_start': False, 'period_end': False, 'category_id': False}
        if filter == 'filter_asset':
            res['value'] = {'period_start': False, 'period_end': False, 'asset_report': False}
        if filter == 'filter_asset_module':
            res['value'] = {'period_start': False, 'period_end': False, 'asset_module_report': False}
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
            periods =  [i[0] for i in cr.fetchall()]
            if periods and len(periods) > 1:
                start_period = periods[0]
                end_period = periods[1]
            if area and filter == 'filter_period':
                area = False
            res['value'] = {'period_start': start_period,
                            'period_end': end_period,
                            'area': area if filter == 'filter_both' else False,
                            'category_id': category_id if filter == 'filter_both' else False}
            if filter != 'filter_period':
                res['value'] = {'period_start': start_period, 'period_end': end_period, 'area': area, }
            else:
                res['value'] = {'period_start': start_period, 'period_end': end_period, 'area': False, 'category_id': False}
        return res
    
    def print_report(self, cr, uid, ids, data, context=None):
        var= self.browse(cr,uid,ids[0],context=context)
        # data['form'].update(self.read(cr, uid, ids, ['filter_cmp',  'area', 'category_id'], context=context)[0])        
        
        if var.reports == '01':
            return {'type': 'ir.actions.report.xml', 'report_name': 'fully_depreciated_assets'}
        if var.reports == '07':
            return {'type': 'ir.actions.report.xml', 'report_name': 'listed_inventory_number'}
        if var.reports == '06':
            return {'type': 'ir.actions.report.xml', 'report_name': 'general_reparation'}
        if var.reports == '08':
            return {'type': 'ir.actions.report.xml', 'report_name': 'account_balances_subaccount'}
        if var.reports == '05':
            return {'type': 'ir.actions.report.xml', 'report_name': 'Reevaluation'}
        if var.reports == '04':
            return {'type': 'ir.actions.report.xml', 'report_name': 'assets_transfers'}
        if var.reports == '03':
            return {'type': 'ir.actions.report.xml', 'report_name': 'reports_of_high_and_low'}
        if var.reports == '02':
            return {'type': 'ir.actions.report.xml', 'report_name': 'assets_by_responsibility_area'}
        if var.reports == '09':
            return {'type': 'ir.actions.report.xml', 'report_name': 'month_depreciation_register'}



df_asset_general_reports()

