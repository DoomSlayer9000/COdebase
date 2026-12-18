from openerp.osv import fields, osv

import tools


class df_sub_ledger_furniture_others(osv.osv):
    _name = "df.sub.ledger.furniture.others"
    _inherit = 'df.asset.asset.sub.ledger'
    _description = "Assets Sub-ledger"
    _auto = False
    _columns = {
        'country': fields.char('Country', size=20, required=True),
        'model': fields.char('Model', size=20, required=True),
        'type': fields.char('Type', size=20, required=True),
        'mark': fields.char('Mark', size=20, required=True),
        'serial_number': fields.char('Serial Number', size=20, required=True),
        'rel_space': fields.char('Space',
                                 help='Space to relate the assets.',
                                 size=20, required=True),  #
        'code': fields.text('Code of Entity', readonly=True),
        'company': fields.text('Name of Entity', size=16, required=False, readonly=True),
        'date': fields.date('Date'),
        'area': fields.text('Area', readonly=True),
        'company_id': fields.many2one('res.company', 'Company', readonly=True),
        'state': fields.selection([('draft', 'Draft'), ('open', 'In use'), ('close', 'Close')], 'State',
                                  readonly=True),
    }

    def init(self, cr):
        """

        :param cr:
        """
        tools.drop_view_if_exists(cr, 'df_sub_ledger_furniture_others')
        cr.execute("""
    	    create or replace view df_sub_ledger_furniture_others as (
                SELECT
                    """ + self.select_depreciation() + """,
                    a.state as state,
                    ah.date as date,
                    a.company_id as company_id,
                    a.furniture_country as country,
                    a.furniture_model as model,
                    a.furniture_type as type,
                    a.furniture_mark as mark,
                    a.furniture_serial_number as serial_number,
                    a.rel_space as rel_space,
                    ar.name as area,
                    c.name as company,
                    c.code as code
                FROM
                    """ + self._from() + """
                    """ + self.inner_join_depreciation() + """
                    left join df_resp_area ar on a.area =ar.id
                    left join res_company c on a.company_id=c.id
                WHERE   ac.groups = '03'
                Group by
                    """ + self.group_by() + """,
                    a.state ,
                    ah.date ,
                    a.company_id,
                    a.furniture_country,
                    a.furniture_model,
                    a.furniture_type,
                    a.furniture_mark,
                    a.furniture_serial_number,
                    a.rel_space,
                    ar.name,
                    c.name,
                    c.code
        )""")


df_sub_ledger_furniture_others()
