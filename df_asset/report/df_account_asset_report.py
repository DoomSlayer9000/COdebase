import openerp.tools as tools
from openerp.osv import fields, osv
from openerp.tools.translate import _


class asset_asset_report(osv.osv):
    _name = "asset.asset.report"
    _inherit = 'asset.asset.report'
    _description = "Assets Analysis"
    _auto = False
    _columns = {
        'area_id': fields.many2one('df.resp.area', 'Responsibility Area'),
        'account_analytic_id': fields.many2one('account.analytic.account', 'Analytic account'),
        'depreciation_date': fields.text('per', readonly=True),
        'purchase_date': fields.text('per', readonly=True)
    }

    _defaults = {
        'purchase_date': ''
    }

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'asset_asset_report')
        cr.execute("""
    	    create or replace view asset_asset_report as (
                select 
                    min(dl.id) as id,
                    dl.name as name,
                    to_char(to_date(dl.depreciation_date, 'YYYY-MM-DD'), 'YYYY-MM') as depreciation_date,
                    to_char(a.purchase_date, 'YYYY-MM') as purchase_date,
                    (CASE WHEN (select min(d.id) from account_asset_depreciation_line as d
                                left join account_asset_asset as ac ON (ac.id=d.asset_id)
                                where a.id=ac.id) = min(dl.id)
                      THEN a.purchase_value
                      ELSE 0
                      END) as gross_value,
                    dl.amount as depreciation_value, 
                    (CASE WHEN dl.move_check
                      THEN dl.amount
                      ELSE 0
                      END) as posted_value,
                    (CASE WHEN NOT dl.move_check
                      THEN dl.amount
                      ELSE 0
                      END) as unposted_value,
                    dl.asset_id as asset_id,
                    dl.move_check as move_check,
                    a.category_id as asset_category_id,
                    a.partner_id as partner_id,
                    a.state as state,
                    count(dl.*) as nbr,
                    a.company_id as company_id,
                    a.area as area_id,
                    ac.account_analytic_id as account_analytic_id

                from account_asset_depreciation_line dl
                    left join account_asset_asset a on (dl.asset_id=a.id)
                    left join df_resp_area ar on (a.area=ar.id)
                    left join account_asset_category ac on (a.category_id=ac.id)
                    left join account_analytic_account an on (ac.account_analytic_id=an.id)
                group by 
                    dl.amount,dl.asset_id,to_char(to_date(dl.depreciation_date, 'YYYY-MM-DD'), 'YYYY-MM'),dl.name,
                    a.purchase_date, dl.move_check, a.state, a.category_id, a.partner_id, a.company_id,
                    a.purchase_value, a.id, a.salvage_value,a.area,ac.account_analytic_id
        )""")

    def read_group(self, cr, uid, domain, fields, groupby, offset=0, limit=None, context=None, orderby=False):


        res = super(asset_asset_report, self).read_group(cr, uid, domain, fields, groupby, offset, limit, context, orderby)

        for x in res:
            if 'depreciation_date' in x.keys():

                year = x['depreciation_date'][:4]
                if x['depreciation_date'][5:7] == '01':
                    month_my = _('January')
                elif x['depreciation_date'][5:7] == '02':
                    month_my = _('February')
                elif x['depreciation_date'][5:7] == '03':
                    month_my = _('March')
                elif x['depreciation_date'][5:7] == '04':
                    month_my = _('April')
                elif x['depreciation_date'][5:7] == '05':
                    month_my = _('May')
                elif x['depreciation_date'][5:7] == '06':
                    month_my = _('June')
                elif x['depreciation_date'][5:7] == '07':
                    month_my = _('July')
                elif x['depreciation_date'][5:7] == '08':
                    month_my = _('August')
                elif x['depreciation_date'][5:7] == '09':
                    month_my = _('September')
                elif x['depreciation_date'][5:7] == '10':
                    month_my = _('October')
                elif x['depreciation_date'][5:7] == '11':
                    month_my = _('November')
                elif x['depreciation_date'][5:7] == '12':
                    month_my = _('December')
                x['depreciation_date'] = month_my + '  ' + year

            if 'purchase_date' in x.keys():

                year = x['purchase_date'][:4]
                if x['purchase_date'][5:7] == '01':
                    month_my = _('January')
                elif x['purchase_date'][5:7] == '02':
                    month_my = _('February')
                elif x['purchase_date'][5:7] == '03':
                    month_my = _('March')
                elif x['purchase_date'][5:7] == '04':
                    month_my = _('April')
                elif x['purchase_date'][5:7] == '05':
                    month_my = _('May')
                elif x['purchase_date'][5:7] == '06':
                    month_my = _('June')
                elif x['purchase_date'][5:7] == '07':
                    month_my = _('July')
                elif x['purchase_date'][5:7] == '08':
                    month_my = _('August')
                elif x['purchase_date'][5:7] == '09':
                    month_my = _('September')
                elif x['purchase_date'][5:7] == '10':
                    month_my = _('October')
                elif x['purchase_date'][5:7] == '11':
                    month_my = _('November')
                elif x['purchase_date'][5:7] == '12':
                    month_my = _('December')
                x['purchase_date'] = month_my + '  ' + year

        return res

asset_asset_report()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
