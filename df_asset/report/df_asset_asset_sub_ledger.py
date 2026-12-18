import openerp.tools as tools
from openerp.osv import fields, osv


class df_asset_asset_sub_ledger(osv.osv):
    _name = "df.asset.asset.sub.ledger"
    _description = "Assets Sub-ledger"
    _auto = False
    _columns = {
        'name': fields.char('History name', size=64, select=1),
        'asset_id': fields.many2one('account.asset.asset', 'Asset'),
        'method_time': fields.selection([('end', 'Ending Date')], 'Time Method',
                                        required=True,
                                        help="The method to use to compute the dates and number of depreciation lines.\n" \
                                             "Ending Date: Choose the time between 2 depreciations and the date the depreciations won't go beyond."),
        'method_number': fields.integer('Number of Depreciations'),
        'method_end': fields.date('Ending date'),
        'note': fields.text('Note'),
        'initial_value': fields.float('Initial value '),
        'input_value': fields.float('Input Value '),
        'output_value': fields.float('Output Value '),
        'now_value': fields.float('Now value '),
        'year_depreciation_tax': fields.float('Year Depreciation tax'),
        'amount_depreciation_month': fields.float('Amount month depreciation'),
        'amount_depreciation_accum': fields.float('Accumulate Amount depreciation'),
        'sequence': fields.integer('Sequence of the history'),
        'inventory_number': fields.char("Inventory Number", size=20,
                                        help="Number of tangible assets inventory."),
        'operation_name': fields.char("Move", size=20),
        'category_id': fields.many2one('account.asset.category', 'Asset category', required=True),
        'group_category': fields.selection([('01', 'Building and construction'),
                                    ('02', 'Machine, equipment and transport'),
                                    ('03', 'Furniture and other objects'),
                                    ('04', 'Animals for work and productive use'),
                                    ('05', 'Permanent plantations'),
                                    ('06', 'Others')
                                   ], 'Groups'),
        'nbr': fields.integer('# of Sub_ledger Lines', readonly=True),
        'area_id': fields.many2one('df.resp.area', 'Responsibility Area'),
        'account_analytic_id': fields.many2one('account.analytic.account', 'Analytic account'),
        'receiver_name': fields.many2one('hr.employee', 'Responsible'),
        'asset_module_id': fields.many2one('df.asset.module', 'Asset Module'),
        'asset_or_module': fields.char("Module Asset and Asset ", size=255)
    }

    def select_depreciation(self):
        cadena_select = """ ah.id as id, a.id as asset_id, null as asset_module_id, ah.sequence as sequence,
                            ah.name as name, ah.asset_or_module as asset_or_module, ac.id as category_id,
                            ah.initial_value as initial_value,ah.input_value as input_value,ah.output_value as output_value,
                            ah.year_depreciation_tax as year_depreciation_tax,
                            ah.amount_depreciation_month as amount_depreciation_month,
                            ah.amount_depreciation_accum as amount_depreciation_accum,
                            ah.inventory_number as inventory_number,
                            ah.now_value as now_value,
                            ah.operation_name as operation_name,
                            a.area as area_id,
                            ac.account_analytic_id as account_analytic_id,
                            a.receiver_name as receiver_name,
                            ac.groups as group_category,
                            count(*) as nbr
                        """
        # ah.method_number as method_number,
        # ah.method_end as method_end,ah.method_time as method_time,ah.note as note,
        return cadena_select
    def select_asset_module(self):
        cadena_select = """ ah.id as id, null as asset_id, a.id as asset_module_id, ah.sequence as sequence,
                            ah.name as name, ah.asset_or_module as asset_or_module, ac.id as category_id,
                            ah.initial_value as initial_value, ah.input_value as input_value, ah.output_value as output_value,
                            ah.year_depreciation_tax as year_depreciation_tax,
                            ah.amount_depreciation_month as amount_depreciation_month,
                            ah.amount_depreciation_accum as amount_depreciation_accum,
                            ah.inventory_number as inventory_number,
                            ah.now_value as now_value,
                            ah.operation_name as operation_name,
                            a.area as area_id,
                            ac.account_analytic_id as account_analytic_id,
                            a.receiver_name as receiver_name,
                            ac.groups as group_category,
                            count(*) as nbr
                        """
        # ah.method_number as method_number,
        # ah.method_end as method_end,ah.method_time as method_time,ah.note as note,
        return cadena_select

    def select_move(self):
        cadena_select = """ ah.id, a.id as asset_id, ah.sequence, ah.name , ac.id as category_id,
                            ah.initial_value,ah.input_value,ah.output_value,
                            ah.year_depreciation_tax,
                            ah.amount_depreciation_month,
                            ah.amount_depreciation_accum,
                            ah.inventory_number,
                            ah.now_value,
                            amc.name as operation_name,
                            count(*) as nbr
                        """
        return cadena_select

    def _from(self):
        cadena_from = "account_asset_history ah"
        return cadena_from

    def inner_join_depreciation(self):
        cadena_join = " left join account_asset_asset a on ah.asset_id = a.id"
        cadena_join += " left join hr_employee hre on (a.receiver_name=hre.id)"
        cadena_join += " left join df_resp_area arr on (a.area=arr.id)"
        cadena_join += " left join account_asset_category ac on a.category_id = ac.id"
        cadena_join += " left join account_analytic_account an on (ac.account_analytic_id=an.id)"
        cadena_join += " left join df_asset_move_category amc on ah.asset_move_category_id = amc.id"
        return cadena_join

    def inner_join_asset_module(self):
        cadena_join = " left join df_asset_module a on ah.asset_module_id = a.id"
        cadena_join += " left join hr_employee hre on (a.receiver_name=hre.id)"
        cadena_join += " left join df_resp_area arr on (a.area=arr.id)"
        cadena_join += " left join account_asset_category ac on a.category_id = ac.id"
        cadena_join += " left join account_analytic_account an on (ac.account_analytic_id=an.id)"
        cadena_join += " left join df_asset_move_category amc on ah.asset_move_category_id = amc.id"
        cadena_join += " where ah.asset_module_id is not null "
        return cadena_join

    def inner_join_move(self):
        cadena_join = "left join df_asset_move am on a.id = am.account_asset_asset_id"
        cadena_join += " left join df_asset_move_category amc on am.asset_move_category_id = amc.id"

        return cadena_join

    def where(self):
        return "where ah.move_id <> null"

    def group_by(self):
        cadena_group = """
                        ac.id, a.id,ah.id,ah.sequence,ah.name,ah.operation_name,ah.asset_or_module,
                        ah.initial_value,ah.year_depreciation_tax,
                        ah.amount_depreciation_month,
                        ah.amount_depreciation_accum,
                        ah.inventory_number,
                        ah.input_value,
                        ah.output_value,
                        ah.now_value,a.area,ac.account_analytic_id,
                        a.receiver_name,ac.groups
                        """
        return cadena_group

    def unir_consulta(self):
        cadena_group = """ Select id ,asset_id, asset_module_id, sequence, name, asset_or_module, category_id,
                            initial_value, input_value, output_value, year_depreciation_tax, amount_depreciation_month,
                            amount_depreciation_accum, inventory_number, now_value, operation_name, area_id,
                            account_analytic_id, receiver_name, group_category,nbr from ((SELECT """ + \
                            self.select_depreciation() + """ FROM """ + self._from() + """""" + self.inner_join_depreciation() + \
                            """ GROUP BY """ + self.group_by() + """ ) UNION ALL (SELECT """ + self.select_asset_module() + """
                            FROM """ + self._from() + """""" + self.inner_join_asset_module() + """ GROUP BY
                            """ + self.group_by() + """)) sub_ledger"""
        return cadena_group

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'df_asset_asset_sub_ledger')
        cr.execute("""
    	    create or replace view df_asset_asset_sub_ledger as (
                    """ + self.unir_consulta() + """

            )""")


df_asset_asset_sub_ledger()

