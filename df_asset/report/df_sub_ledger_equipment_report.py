from openerp.osv import fields, osv

import tools


class df_sub_ledger_equipment_report(osv.osv):
    _name = "df.sub.ledger.equipment.report"
    _inherit = 'df.asset.asset.sub.ledger'
    _description = "Assets Equips Sub-ledger"
    _auto = False
    _columns = {
        'country': fields.char('Country', size=20, required=True),
        'model': fields.char('Model', size=20, required=True),
        'type': fields.char('Type', size=20, required=True),
        'mark': fields.char('Mark', size=20, required=True),
        'serial_number': fields.char('Serial Number', size=20, required=True),
        'tonnage': fields.char('Tonnage', size=20, required=True),
        'chassis_number': fields.char('Chassis Number', size=20, required=True),
        'manufacture_date': fields.date('Manufacture date', size=20, required=True),
        'number_motor': fields.char('Number motor', size=20, required=True),
        'fuel_type': fields.char('Fuel type', size=20, required=True),
        'power': fields.char('Power', size=20),
        'chapa': fields.char('Plates', size=20, required=True),
        'space_add': fields.char('Space', help='Space for larger aggregates and possible replacements.',
                                 size=20, required=True),
        'code': fields.text('Code of Entity', readonly=True),
        'company': fields.text('Name of Entity', size=16, required=False, readonly=True),
        'area': fields.text('Area', readonly=True),
        'date': fields.char('date', size=16),
        'state': fields.selection([('draft', 'Draft'), ('open', 'In use'), ('close', 'Close')], 'State',
                                  readonly=True),
        'company_id': fields.many2one('res.company', 'Company', readonly=True),
    }

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'df_sub_ledger_equipment_report')
        cr.execute("""
    	    create or replace view df_sub_ledger_equipment_report as (
                SELECT
                    """ + self.select_depreciation() + """,
                    a.state as state,
                    ah.date as date,
                    a.company_id as company_id,
                    ar.name as area,
                    a.transport_country as country,
                    a.transport_model as model ,
                    a.equipment_type as type,
                    a.transport_mark as mark,
                    a.transport_serial_number as serial_number ,
                    a.transport_tonnage as tonnage,
                    a.transport_chassis_number as chassis_number,
                    a.transport_manufacture_date as manufacture_date,
                    a.transport_number_motor as number_motor,
                    a.transport_fuel_type as fuel_type,
                    a.transport_power as power,
                    a.transport_chapa as chapa,
                    a.transport_space_add as space_add,
                    c.name as company,
                    c.code as code

                FROM
                    """ + self._from() + """
                    """ + self.inner_join_depreciation() + """
                    left join df_resp_area ar on a.area =ar.id
                    left join res_company c on a.company_id=c.id
                WHERE   ac.groups = '02'
                Group by
                    """ + self.group_by() + """,
                    a.state,
                    ah.date,
                    a.company_id,
                    ar.name,
                    a.transport_country,
                    a.transport_model,
                    a.equipment_type,
                    a.transport_mark,
                    a.transport_serial_number,
                    a.transport_tonnage,
                    a.transport_chassis_number,
                    a.transport_manufacture_date,
                    a.transport_number_motor,
                    a.transport_fuel_type,
                    a.transport_power,
                    a.transport_chapa,
                    a.transport_space_add ,
                    c.name,
                    c.code
        )""")


df_sub_ledger_equipment_report()
