from openerp.osv import fields, osv

import tools


class df_sub_ledger_animals_report(osv.osv):
    _name = "df.sub.ledger.animals.report"
    _inherit = 'df.asset.asset.sub.ledger'
    _description = "Assets Animals Sub-ledger"
    _auto = False
    _columns = {
        'code': fields.text('Code of Entity', readonly=True),
        'company': fields.text('Name of Entity', size=16, required=False, readonly=True),
        'area': fields.text('Area', readonly=True),
        'date': fields.char('date', size=16),
        'state': fields.selection([('draft', 'Draft'), ('open', 'In use'), ('close', 'Close')], 'State',
                                  readonly=True),
        'company_id': fields.many2one('res.company', 'Company', readonly=True),
        'purpose': fields.char('Purpose', size=20, required=True),
        'identification_number': fields.char('Identification Number', size=20, required=True),
    }

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'df_sub_ledger_animals_report')
        cr.execute("""
    	    create or replace view df_sub_ledger_animals_report as (
                SELECT
                        """ + self.select_depreciation() + """,
                        a.state as state,
                        ah.date as date,
                        a.company_id as company_id,
                        ar.name as area,
                        c.name as company,
                        c.code as code,
                        a.animals_purpose as purpose,
                        a.identification_number as identification_number
                FROM
                        """ + self._from() + """
                        """ + self.inner_join_depreciation() + """
                        left join df_resp_area ar on a.area =ar.id
                        left join res_company c on a.company_id=c.id
                WHERE   ac.groups = '04'
                Group by
                        """ + self.group_by() + """,
                        ah.date,
                        a.company_id,
                        a.state,
                        ar.name,
                        c.name,
                        c.code,
                        a.animals_purpose,
                        a.identification_number
        )""")


df_sub_ledger_animals_report()
