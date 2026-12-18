from openerp.osv import fields, osv
import tools


class df_sub_ledger_permanent_plant(osv.osv):
    _name = "df.sub.ledger.permanent.plant"
    _inherit = 'df.asset.asset.sub.ledger'
    _description = "Sub-ledger Permanent Plant"
    _auto = False
    _columns = {
        'area': fields.char('Area', size=4, select=1),
        'date': fields.char('Date', size=4, select=1),
        'company_id': fields.many2one('res.company', 'Company', readonly=True),
        'state': fields.selection([('draft', 'Draft'), ('open', 'In use'), ('close', 'Close')], 'State',
                                  readonly=True),
        'code': fields.text('Code of Entity', readonly=True),
        'company': fields.text('Name of Entity', size=16, required=False, readonly=True),
    }

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'df_sub_ledger_permanent_plant')
        cr.execute("""
    	    create or replace view df_sub_ledger_permanent_plant as(
            SELECT
                    """ + self.select_depreciation() + """,
                    a.state as state,
                    ah.date as date,
                    a.company_id as company_id,
                    ar.name as area,
                    c.name as company,
                    c.code as code
            FROM
                    """ + self._from() + """
                    """ + self.inner_join_depreciation() + """
                    left join df_resp_area ar on a.area =ar.id
                    left join res_company c on a.company_id=c.id
            WHERE   ac.groups = '05'
            Group by
                     """ + self.group_by() + """,
                    ah.date,
                    a.company_id,
                    a.state,
                    ar.name,
                    c.name,
                    c.code
        )""")


df_sub_ledger_permanent_plant()
