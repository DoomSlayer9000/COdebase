from openerp.osv import fields, osv

import tools


class df_sub_ledger_building_construct(osv.osv):
    _name = "df.sub.ledger.building.construct"
    _inherit = 'df.asset.asset.sub.ledger'
    _description = "Building and Construction sub-ledger"
    _auto = False
    _columns = {
        'code': fields.text('Code of Entity', readonly=True),
        'company': fields.text('Name of Entity', size=16, required=False, readonly=True),
        'space_area': fields.char('Space', size=64, select=1),
        'area': fields.text('Area', readonly=True),
        'date': fields.char('date', size=16),
        'state': fields.selection([('draft', 'Draft'), ('open', 'In use'), ('close', 'Close')], 'State',
                                  readonly=True),
        'company_id': fields.many2one('res.company', 'Company', readonly=True)
    }

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'df_sub_ledger_building_construct')

        cr.execute("""
    	    create or replace view df_sub_ledger_building_construct as (
                SELECT
                    """ + self.select_depreciation() + """,
                    a.state as state,
                    ah.date as date,
                    a.company_id as company_id,
                    ar.name as area,
                    a.space_area as space_area,
                    c.name as company,
                    c.code as code
                FROM
                    """ + self._from() + """
                    """ + self.inner_join_depreciation() + """
                    left join df_resp_area ar on a.area =ar.id
                    left join res_company c on a.company_id=c.id
                WHERE   ac.groups = '01'
                Group by
                    """ + self.group_by() + """,
                    ah.date,
                    a.company_id,
                    a.state,
                    ar.name,
                    a.space_area,
                    c.name,
                    c.code


        )""")


df_sub_ledger_building_construct()
