# -*- coding: utf-8 -*-
from openerp.osv import fields, osv, orm
from datetime import datetime
from dateutil.relativedelta import relativedelta
from lxml import etree
from xml.dom import minidom
import time
import datetime
from openerp.tools.translate import _
import time
from datetime import datetime
import calendar
from dateutil.relativedelta import relativedelta
import decimal_precision as dp
import netsvc

class df_local(osv.osv):
    """ Adds a list of department and a responsible to a local. """
    _inherit = "df.local"

    def unlink(self, cr, uid, ids, context=None):
        '''
        Delete records with given ids.
        @param cr: the current row, from the database cursor,
        @param uid: current user id
        @type uid: integer
        @param ids:  object id or list of object ids,
        @param context: (optional) context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        @type context: dictionary
        @return: Return to delete record.
        @raise Warning: * if the responsibility area contains assets.
        '''
        resp_area_obj = self.pool.get('df.resp.area')
        for local in self.browse(cr, uid, ids, context=context):
            if resp_area_obj.search(cr, uid, [('local_id', '=', local.id)]):
                raise osv.except_osv(_('Warning'),
                                     _('You cant not remove an local that contains area of responsibility.'))
        return super(df_local, self).unlink(cr, uid, ids, context=context)
df_local()

class df_asset_company(osv.osv):
    _name = 'res.company'
    _inherit = 'res.company'
    _columns = {
    'asset_opening_done': fields.boolean('Stock Opening Done'),
    #'stock_active_period_id': fields.many2one('account.period', 'Period'),
    'asset_opening_date': fields.datetime('Date', select=True),
    }
    _defaults = {
    'asset_opening_done': False
    }


df_asset_company()


class df_resp_area(osv.osv):
    '''
    This is a class that saves all information relating to areas of responsibility for the assets.

    The important fields: \
        -- responsible: The field with name "Responsible" \
         is the relation many2one with class hr.employee for specify the \
         responsible of responsibility area.
        -- employee_ids:The field with name "List of Employees" \
         is the relation many2many with class hr.employee for specify the \
         list of employees in the area of responsibility.
        -- account_analytic_id: The field with name "Analytic account" \
         is the relation many2one with class account.analytic.account for specify the \
         analytic account used for the responsibility area.
         -- local_id: The field with name "Local" \
         is the relation many2one with class df.local to specify the \
         local to which belongs the responsibility area.
    '''
    _name = "df.resp.area"
    _description = "Area of responsibility"

    def _check_code(self, cr, uid, ids, context=None):
        '''
        Verify that the code of the area of responsibility is not repeated in the company.
        @param cr: database cursor
        @param uid: current user id
        @type uid: integer
        @param ids:  object id or list of object ids,
        @param context: (optional) context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        @type context: dictionary
        @return: True or False
        '''
        asset_category = self.pool.get('df.resp.area')
        category_obj = self.browse(cr, uid, ids[0], context)
        asset_category_id = asset_category.search(cr, uid, [('code', '=', category_obj.code),
                                                            ('company_id', '=', category_obj.company_id.id)])
        if asset_category_id[0] != category_obj.id:
            return False
        return True

    _columns = {
        'name': fields.char('Name', size=255, required=True, help='Name of responsibility area'),
        'code': fields.char('Code', size=30, required=True, help='Code of responsibility area'),
        'description': fields.text('Description'),
        'unity': fields.char('Countable Unit', size=30),
        'responsible': fields.many2one('hr.employee', 'Responsible'),
        #'sub_responsible': fields.many2one('hr.employee', 'Sub Responsible'),
        'employee_ids': fields.many2many('hr.employee', 'hr_employee_resp_area_rel', 'resp_id', 'area_id',
                                         'List of Employees', required=True,
                                         help='List of employees of responsibility area'),
        'account_analytic_id': fields.many2one('account.analytic.account', 'Analytic account'),
        'company_id': fields.many2one('res.company', 'Company'),
        'local_id': fields.many2one('df.local', 'Local'),
    }

    def unlink(self, cr, uid, ids, context=None):
        '''
        Delete records with given ids.
        @param cr: the current row, from the database cursor,
        @param uid: current user id
        @type uid: integer
        @param ids:  object id or list of object ids,
        @param context: (optional) context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        @type context: dictionary
        @return: Return to delete record.
        @raise Warning: * if the responsibility area contains assets.
        '''
        asset_obj = self.pool.get('account.asset.asset')
        for area in self.browse(cr, uid, ids, context=context):
            if asset_obj.search(cr, uid, [('area', '=', area.id)]):
                raise osv.except_osv(_('Warning'),
                                     _('You cant not remove an area of responsibility that contains assets.'))
        return super(df_resp_area, self).unlink(cr, uid, ids, context=context)

    _defaults = {
        'company_id': lambda self, cr, uid, context: self.pool.get('res.company')._company_default_get(cr, uid,
                                                                                                       'account.asset.asset',
                                                                                                       context=context),
    }
    _constraints = [
        (_check_code, "The code already exists in company!", ['code', 'company_id'])
    ]
    #_sql_constraints = [
    #    ('code_unique', 'unique(code)', 'The code of responsibility area already exists!'),
    #]

    def onchange_local(self, cr, uid, ids, local_id, context=None):
        '''
        Function that controls the change in the local
        @param cr: the current row, from the database cursor,
        @param uid: current user id
        @type uid: integer
        @param local_id: the identifier of local entered by the user,
        @type local_id: integer
        @param context: (optional) context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        @type context: dictionary
        @return: Returns a dictionary containing the definition for fields related to the selected local.
        @type: dictionary
        '''
        res = {'value': {}, 'domain': {}}
        local = self.pool.get('df.local').browse(cr, uid, local_id, context=context)
        employee_obj = self.pool.get('hr.employee')
        employee_ids = []
        responsible = []
        account_analytic_ids = []
        for department in local.department_ids:
            account_analytic_ids.append(department.account_id.id)
            employee_obj_ids = employee_obj.search(cr, uid, [('department_id', '=', department.id)])
            if employee_obj_ids:
                for employee in employee_obj_ids:
                    employee_ids.append(employee)
                    # Para que solo salgan los trabajadores que no son responsable de un área
                    #area_ids = self.search(cr, uid, [('responsible', '=', employee)])
                    #if not area_ids:
                    responsible.append(employee)
        if employee_ids:
            res['value']['employee_ids'] = employee_ids
            res['domain']['employee_ids'] = [('id', 'in', employee_ids)]
            res['value']['responsible'] = False
            #res['domain']['responsible'] = [('id', 'in', employee_ids)]
            res['domain']['responsible'] = [('id', 'in', responsible)]
        else:
            res['value']['employee_ids'] = False
            res['domain']['employee_ids'] = [('id', 'in', (False))]
            res['value']['responsible'] = False
            res['domain']['responsible'] = [('id', 'in', (False))]
        if account_analytic_ids:
            res['value']['account_analytic_id'] = False
            res['domain']['account_analytic_id'] = [('id', 'in', account_analytic_ids)]
        else:
            res['value']['account_analytic_id'] = False
            res['domain']['account_analytic_id'] = [('id', 'in', (False))]
        return res

    def create(self, cr, uid, vals, context=None):
        '''
        Create a new record.

        @param cr: database cursor
        @param uid: current user id
        @type uid: integer
        @param vals: field values for new record,
        @type vals: dictionary
        @param context: optional context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        @type context: dictionary
        @return: id of new record created
        '''
        #asset_id = super(df_asset_module, self).create(cr, uid, vals, context=context)
        asset_id = super(df_resp_area, self).create(cr, uid, vals, context=context)
        #if vals.get('code',False):
        #    self.compute_depreciation_board(cr, uid, [asset_id], context=context)
        return asset_id

df_resp_area()


class df_asset_furniture_type(osv.osv):
    '''
    This class save the data from type of machinery which has the asset
    '''
    _name = "df.asset.furniture.type"
    _description = "Type of furniture"

    def _check_name(self, cr, uid, ids, context=None):
        '''
        Verify that the name of the type furniture is not repeated in the company.
        @param cr: database cursor
        @param uid: current user id
        @type uid: integer
        @param ids:  object id or list of object ids,
        @param context: (optional) context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        @type context: dictionary
        @return: True or False
        '''
        asset_category = self.pool.get('df.asset.furniture.type')
        category_obj = self.browse(cr, uid, ids[0], context)
        asset_category_id = asset_category.search(cr, uid, [('name', '=', category_obj.code),
                                                            ('company_id', '=', category_obj.company_id.id)])
        if asset_category_id[0] != category_obj.id:
            return False
        return True
    _columns = {
        'name': fields.char('Name', size=30, required=True, help='Name of the type of furniture.'),
        'description': fields.text('Description'),
        'company_id': fields.many2one('res.company', 'Company'),
    }
    _constraints = [
        (_check_name, "The name already exists in company!", ['name', 'company_id'])
    ]


df_asset_furniture_type()


class df_asset_machinery_type(osv.osv):
    '''
    This class save the data from type of furniture which has the asset
    '''
    _name = "df.asset.machinery.type"
    _description = "Machinery type"

    def _check_name(self, cr, uid, ids, context=None):
        '''
        Verify that the name of the type machinery is not repeated in the company.
        @param cr: database cursor
        @param uid: current user id
        @type uid: integer
        @param ids:  object id or list of object ids,
        @param context: (optional) context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        @type context: dictionary
        @return: True or False
        '''
        asset_category = self.pool.get('df.asset.machinery.type')
        category_obj = self.browse(cr, uid, ids[0], context)
        asset_category_id = asset_category.search(cr, uid, [('name', '=', category_obj.code),
                                                            ('company_id', '=', category_obj.company_id.id)])
        if asset_category_id[0] != category_obj.id:
            return False
        return True
    _columns = {
        'name': fields.char('Name', size=30, required=True, help='Name of the type of machinery.'),
        'description': fields.text('Description'),
        'company_id': fields.many2one('res.company', 'Company'),
    }
    _constraints = [
        (_check_name, "The name already exists in company!", ['name', 'company_id'])
    ]


df_asset_machinery_type()


class df_asset_module(osv.osv):
    '''
    This class saves all the information of the assets modules. \
    It has almost the same attributes as 'account.asset.asset'.
    The important fields:
        -- bigger_permanence_asset: To specify the identifier \
        of the asset with greater permanence.
        -- purchase_value: To specify the total value of the \
        module which is composed by the sum of the values ​​of \
        each asset component of the module
    '''
    _name = "df.asset.module"
    _description = "Asset module"

    def name_get(self, cr, uid, ids, context=None):
        '''
        Redefines a new name for the asset modules.
        @param cr: the current row, from the database cursor,
        @param uid: current user id
        @type uid: integer
        @param ids:  object id or list of object ids,
        @param context: (optional) context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        @type context: dictionary
        @return: return a list with the new name.
        @type:list
        '''
        if context is None:
            context = {}
        if not ids:
            return []
            #reads = self.read(cr, uid, ids, ['name', 'code', 'category_id'], context=context)
        reads = self.browse(cr, uid, ids, context=context)
        res = []
        for record in reads:
            name = record.name
            code = record.code
            if record.category_id:
                name = record.category_id.name + ' / ' + name
                if code:
                    name = name + ' - ' + code
            res.append((record.id, name))
        return res

    def _get_default_initial_load(self, cr, uid, context=None):
        return context.get('initial_load', False)

    def _get_default_area(self, cr, uid, context=None):
        return context.get('area', False)

    def _get_default_receiver_name(self, cr, uid, context=None):
        return context.get('receiver_name', False)

    def _get_default_category_id(self, cr, uid, context=None):
        return context.get('category_id', False)

    def _company_default_get(self, cr, uid, object=False, field=False, context=None):
        """
        Check if the object for this company have a default value
        """
        if not context:
            context = {}
        proxy = self.pool.get('multi_company.default')
        args = [
            ('object_id.model', '=', object),
            ('field_id', '=', field),
        ]

        ids = proxy.search(cr, uid, args, context=context)
        user = self.pool.get('res.users').browse(cr, uid, uid, context=context)
        for rule in proxy.browse(cr, uid, ids, context):
            if eval(rule.expression, {'context': context, 'user': user}):
                return rule.company_dest_id.id
        return user.company_id.id

    def _amount_residual(self, cr, uid, ids, name, args, context=None):
        '''
        Function to calculate the residual value of the asset.
        @param cr: database cursor
        @param uid: current user id
        @type uid: integer
        @param ids:  object id or list of object ids
        @param context: (optional) context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        @type context: dictionary
        @return: Returns a dictionary with the residual value of each asset.
        '''
        res = {}
        for asset in self.browse(cr, uid, ids, context):
            res[asset.id] = asset.purchase_value - asset.value_amount_depreciation

        return res

    def _compute_board_amount(self, cr, uid, asset, i, residual_amount, amount_to_depr, undone_dotation_number,
                              posted_depreciation_line_ids, total_days, depreciation_date, context=None):
        #by default amount = 0
        amount_precision = dp.get_precision('Account')(cr)[1]
        amount = 0
        if i == undone_dotation_number:
            amount = residual_amount
        else:
            if asset.method == 'linear':
                #amount = amount_to_depr / (undone_dotation_number - len(posted_depreciation_line_ids))
                amount = ((amount_to_depr * asset.depreciation_tax) / 100 ) / 12

                if asset.prorata:
                    amount = amount_to_depr / asset.method_number
                    days = total_days - float(depreciation_date.strftime('%j'))
                    if i == 1:
                        amount = (amount_to_depr / asset.method_number) / 12 #total_days * days
                    elif i == undone_dotation_number:
                        amount = (amount_to_depr / asset.method_number) / 12 #total_days * (total_days - days)
            elif asset.method == 'degressive':
                amount = residual_amount * asset.method_progress_factor
                if asset.prorata:
                    days = total_days - float(depreciation_date.strftime('%j'))
                    if i == 1:
                        amount = (residual_amount * asset.method_progress_factor) / total_days * days
                    elif i == undone_dotation_number:
                        amount = (residual_amount * asset.method_progress_factor) / total_days * (total_days - days)
        return round(amount, amount_precision)

    def _compute_board_amount_sum_asset(self, cr, uid, asset_module, depreciation_date, context=None):
        '''
        This function is to get the total sum of the amounts of depreciation \
        of all asset components of the module.
        @param cr: database cursor
        @param uid: current user id
        @type uid: integer
        @param asset_module: object
        @param depreciation_date: start depreciation date
        @type depreciation_date: datetime
        @param context: (optional) context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        @type context: dictionary
        @return: Returns amount to depreciate.
        @type:float
        '''
        #by default amount = 0
        amount_precision = dp.get_precision('Account')(cr)[1]
        amount = 0
        cant_asset = 0
        depreciation_lin_obj = self.pool.get('account.asset.depreciation.line')
        depreciation_date = depreciation_date.strftime('%Y-%m-%d')
        for asset in asset_module.account_asset_asset_ids:
            depreciation_line = depreciation_lin_obj.search(cr, uid, [('depreciation_date', '=', depreciation_date), ('asset_id', '=', asset.id)])
            if depreciation_line and asset.state == 'open':
                amount += depreciation_lin_obj.browse(cr, uid, depreciation_line, context=context)[0].amount
                cant_asset += 1
        return round(amount, amount_precision)


    def _compute_board_undone_dotation_nb(self, cr, uid, asset, depreciation_date, total_days, context=None):
        '''
        Redeploying the function '_compute_board_undone_dotation_nb' \
        to calculate the number of lines of depreciation.
        @param cr: database cursor
        @param uid: current user id
        @type uid: integer
        @param ids:  object id or list of object ids
        @param asset: object
        @param depreciation_date: start depreciation date
        @type depreciation_date: datetime
        @param context: (optional) context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        @type context: dictionary
        @return: Return the number of lines
        @type:integer
        '''
        undone_dotation_number = asset.method_number
        if asset.method_time == 'end':
            end_date = datetime.strptime(asset.method_end, '%Y-%m-%d')
            undone_dotation_number = 0
            while depreciation_date <= end_date:
                depreciation_date = (
                datetime(depreciation_date.year, depreciation_date.month, depreciation_date.day) + relativedelta(
                    months=+asset.method_period))
                undone_dotation_number += 1
        if asset.prorata:
            undone_dotation_number += 1
        return undone_dotation_number

    def compute_depreciation_board(self, cr, uid, ids, new_value_residual=None, context=None):
        '''
        Redeploying the function 'compute_depreciation_board' \
        to create the lines of depreciation for asset module
        @param cr: database cursor
        @param uid: current user id
        @type uid: integer
        @param ids:  object id or list of object ids
        @param new_value_residual: residual value of the asset module
        @type new_value_residual: float
        @param context: (optional) context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        @type context: dictionary
        @return: Return True
        '''
        if isinstance(ids,(int,long)):
            ids = [ids]
        if self.browse(cr, uid, ids, context)[0].category_id:
            depreciation_lin_obj = self.pool.get('account.asset.depreciation.line')
            #print context
            for asset_module in self.browse(cr, uid, ids, context=context):
                if asset_module.value_residual == 0.0:
                    continue
                posted_depreciation_line_ids = depreciation_lin_obj.search(cr, uid, [('asset_module_id', '=', asset_module.id),
                                                                                    ('move_id', '!=', False)])
                old_depreciation_line_ids = []
                _old_depreciation_line_ids = []
                _deprec_value = 0.0
                # if context.get('valuation', False) == False:
                #    old_depreciation_line_ids = depreciation_lin_obj.search(cr, uid, [('asset_module_id', '=', asset_module.id),
                #                                                                      ('move_id', '=', False)])
                #    if context.get('compute_depreciation', False) == 1:
                #        _old_depreciation_line_ids = depreciation_lin_obj.search(cr, uid, [
                #            ('depreciation_date', '<=', asset_module.depreciation_date), ('asset_module_id', '=', asset_module.id),
                #            ('move_id', '=', False)])
                #        _old_depreciation_line_ids_n = depreciation_lin_obj.search(cr, uid, [
                #            ('depreciation_date', '=', asset_module.depreciation_date), ('asset_module_id', '=', asset_module.id),
                #            ('move_id', '=', False)])
                #
                #    _dif_old = [elold for elold in old_depreciation_line_ids if elold not in _old_depreciation_line_ids]
                #    old_depreciation_line_ids = _dif_old
                #    if context.get('high_restructuring', False) == True:
                #        _deprec_value = context.get('deprec_acum', False)
                #
                #         #print _deprec_amount
                # else:
                #    old_depreciation_line_ids = depreciation_lin_obj.search(cr, uid, [
                #        ('depreciation_date', '>=', asset_module.depreciation_date), ('asset_module_id', '=', asset_module.id),
                #        ('move_id', '=', False)])
                #    _old_depreciation_line_ids = depreciation_lin_obj.search(cr, uid, [
                #        ('depreciation_date', '<', asset_module.depreciation_date), ('asset_module_id', '=', asset_module.id),
                #        ('move_id', '=', False)])
                #
                #    _last_depreciation_line_ids = depreciation_lin_obj.search(cr, uid, [
                #        ('depreciation_date', '<', asset_module.depreciation_date), ('asset_module_id', '=', asset_module.id),
                #        ('move_id', '=', False)], order='depreciation_date desc', limit=1)
                #
                #    _deprec_amount = depreciation_lin_obj.read(cr, uid, _last_depreciation_line_ids,
                #                                               ['depreciated_value'], context=context)
                #    #print _deprec_amount
                #
                #    if _deprec_amount:
                #        _deprec_value = _deprec_amount[0]['depreciated_value']
                old_depreciation_line_ids = depreciation_lin_obj.search(cr, uid, [ ('asset_module_id', '=', asset_module.id),
                        ('move_id', '=', False)])
                if old_depreciation_line_ids:
                    depreciation_lin_obj.unlink(cr, uid, old_depreciation_line_ids, context=context)

                amount_to_depr = residual_amount = asset_module.value_residual
                if new_value_residual:
                    amount_to_depr = asset_module.purchase_value
                    residual_amount = new_value_residual
                else:
                    amount_to_depr = residual_amount = asset_module.purchase_value

                if asset_module.prorata:
                    depreciation_date = datetime.strptime(
                        self._get_last_depreciation_date(cr, uid, [asset_module.id], context)[asset_module.id], '%Y-%m-%d')
                else:
                    #depreciation_date = 1st January of purchase year
                    purchase_date = datetime.strptime(asset_module.purchase_date, '%Y-%m-%d')
                    depreciation_date = datetime(purchase_date.year, 1, 1)
                    if asset_module.depreciation_date:
                        dp_date = datetime.strptime(asset_module.depreciation_date, '%Y-%m-%d')
                        depreciation_date = datetime(dp_date.year, dp_date.month, 1)
                    else:
                        depreciation_date = datetime(purchase_date.year, purchase_date.month, 1)

                day = depreciation_date.day
                month = depreciation_date.month
                year = depreciation_date.year
                total_days = (year % 4) and 365 or 366
                day = depreciation_date.day

                undone_dotation_number = self._compute_board_undone_dotation_nb(cr, uid, asset_module, depreciation_date,
                                                                                total_days, context=context)
                finish_depreciation_posted_line_ids = depreciation_lin_obj.search(cr, uid, [ ('asset_module_id', '=', asset_module.id),
                        ('move_id', '!=', False)], order='depreciation_date desc')
                if finish_depreciation_posted_line_ids:
                    finish_depreciation_posted_line = depreciation_lin_obj.browse(cr, uid,finish_depreciation_posted_line_ids[0], context)
                    finish_depreciated_date_posted = datetime.strptime(finish_depreciation_posted_line.depreciation_date, '%Y-%m-%d')
                    depreciation_date = (finish_depreciated_date_posted + relativedelta(months=+asset_module.method_period))
                    day = depreciation_date.day
                    month = depreciation_date.month
                    year = depreciation_date.year
                    total_days = (year % 4) and 365 or 366
                    day = depreciation_date.day
                    undone_dotation_number -= len(finish_depreciation_posted_line_ids)
                #deprec_inst = []
                #if posted_depreciation_line_ids:
                #    deprec_inst = depreciation_lin_obj.read(cr, uid, posted_depreciation_line_ids,
                #                                            ['depreciation_date'], context=context)
                #    if deprec_inst:
                #        deprec_inst = [d['depreciation_date'] for d in deprec_inst]
                #
                #if _old_depreciation_line_ids:
                #    _deprec_inst = depreciation_lin_obj.read(cr, uid, _old_depreciation_line_ids, ['depreciation_date'],
                #                                             context=context)
                #    if _deprec_inst:
                #        _deprec_inst = [d['depreciation_date'] for d in _deprec_inst]
                #        for _dp in _deprec_inst:
                #            deprec_inst.append(_dp)

                #for x in range(len(posted_depreciation_line_ids), undone_dotation_number):
                index_save = 0
                for x in range(0, undone_dotation_number):
                    i = x + 1
                    amount = self._compute_board_amount_sum_asset(cr, uid, asset_module,depreciation_date, context=context)
                    #amount = self._compute_board_amount(cr, uid, asset_module, i, residual_amount, amount_to_depr,
                    #                                    undone_dotation_number, posted_depreciation_line_ids,
                    #                                    total_days, depreciation_date, context=context)
                    residual_amount -= amount
                    if depreciation_date.strftime('%Y-%m-%d'):
                        depreciated_value = 0.0
                        #if not index_save and _deprec_value:
                        #    depreciated_value = _deprec_value
                        #else:
                        depreciated_value = (asset_module.purchase_value - asset_module.salvage_value) - (
                        residual_amount + amount)
                        index_save += 1
                        vals = {
                            'amount': amount,
                            'asset_module_id': asset_module.id,
                            'asset_or_module': asset_module.category_id.name + '/' + asset_module.name + '-' + asset_module.code,
                            'sequence': i,
                            'name': str(asset_module.id) + '/' + str(i),
                            'remaining_value': residual_amount,
                            'depreciated_value': depreciated_value,
                            'depreciation_date': depreciation_date.strftime('%Y-%m-%d'),
                            'company_id': asset_module.company_id.id or False,
                            'company_code': asset_module.company_id.code or False,
                            'inventory_number': asset_module.inventory_number,
                            'purchase_value': asset_module.purchase_value,
                            #'close_date': asset_module.close_date,
                            'depreciation_tax': asset_module.depreciation_tax
                        }
                        depreciation_lin_obj.create(cr, uid, vals, context=context)
                        # Considering Depr. Period as months
                    depreciation_date = (datetime(year, month, day) + relativedelta(months=+asset_module.method_period))
                    day = depreciation_date.day
                    month = depreciation_date.month
                    year = depreciation_date.year
        return True

    def _check_code_asset(self, cr, uid, ids, context=None):
        asset_module = self.browse(cr, uid, ids[0], context)
        asset_code = self.pool.get('account.asset.asset')
        asset_id = asset_code.search(cr, uid,
                                     [('inventory_number', '=', asset_module.inventory_number), ('company_id', '=', asset_module.company_id.id), ('asset_module_id', '=', False)])
        asset_module_id = self.search(cr, uid,
                                     [('inventory_number', '=', asset_module.inventory_number), ('company_id', '=', asset_module.company_id.id)])
        if not asset_module.inventory_number:
            return True
        elif asset_module_id and asset_module_id[0] != asset_module.id:
            return False
        elif asset_id:
            return False
        return True
    def _check_code_asset_module(self, cr, uid, ids, inventory_number,context=None):
        asset_module = self.browse(cr, uid, ids, context)
        asset_code = self.pool.get('account.asset.asset')
        asset_id = asset_code.search(cr, uid,
                                     [('inventory_number', '=', inventory_number), ('company_id', '=', asset_module[0].company_id.id), ('asset_module_id', '=', False)])
        asset_module_id = self.search(cr, uid,
                                     [('inventory_number', '=', inventory_number), ('company_id', '=', asset_module[0].company_id.id)])
        if not asset_module[0].inventory_number:
            return True
        elif asset_module_id and asset_module_id[0] != asset_module[0].id:
            return False
        elif asset_id:
            return False
        return True


    _columns = {
        'name': fields.char('Name', size=20, required=True, help='Name of the asset module.',readonly=True,
                            states={'draft': [('readonly', False)], 'idler': [('readonly', True)]}),
        'code': fields.char('Code', size=6, help='Code of the asset module'),
        'purchase_value': fields.float('Gross value ', readonly=True,
                                       states={'draft': [('readonly', False)], 'idler': [('readonly', True)]},
                                       help='Represent the acquisition value of the module',
                                       digits_compute=dp.get_precision('Account')),
        'area': fields.many2one('df.resp.area', 'Area of responsibility'),
        #'value_residual': fields.function(_amount_residual, method=True, digits_compute=dp.get_precision('Account'),
        #                                  string='Residual Value'),
        'inventory_number': fields.char("Number of inventory", size=20, readonly=True,
                                        states={'open': [('readonly', False)], 'idler': [('readonly', True)]}),
        'note': fields.text('Note'),
        'close_date': fields.date('Close Date'),
        'purchase_date': fields.date('Purchase Date', readonly=True,
                                     states={'draft': [('readonly', False)], 'idler': [('readonly', True)]},
                                     help='Purchase date of the asset module'),
        'receiver_name': fields.many2one('hr.employee', 'Receptor name',
                                         states={'open': [('readonly', False)], 'idler': [('readonly', True)]}),
        'depreciation_tax': fields.float('Depreciation tax', states={'open': [('readonly', False)]},
                                         digits_compute=dp.get_precision('Account')),
        #'depreciation_tax_range': fields.selection(_depreciation_tax_get, 'Depreciation tax', required=True,
        #                          size=32),
        'method_time': fields.selection([('end', 'Ending date')], 'Time Method', required=False, readonly=True,
                                        states={'draft': [('readonly', False)], 'idler': [('readonly', True)]},
                                        help="Method used to obtain the date of depreciation."),
        'method': fields.selection([('linear', 'Linear')], 'Computation Method', required=False,
                                   readonly=True,
                                   states={'draft': [('readonly', False)], 'idler': [('readonly', True)]},
                                   help="Method used to calculate the amount of the depreciation."),
        'method_number': fields.integer('Number of depreciation', readonly=True,
                                        states={'draft': [('readonly', False)], 'idler': [('readonly', True)]},
                                        help="Calculates Depreciation within specified interval"),
        'method_period': fields.integer('Period length', required=False, readonly=True,
                                        states={'draft': [('readonly', False)], 'idler': [('readonly', True)]},
                                        help="Represents the estimated time in months between the depreciation of a period."),
        'method_end': fields.date('Ending date', readonly=True, ),
        'method_progress_factor': fields.float('Degressive factor', readonly=True,
                                               states={'draft': [('readonly', False)], 'idler': [('readonly', True)]}),
        'value_residual': fields.function(_amount_residual, method=True, digits_compute=dp.get_precision('Account'),
                                          string='Residual Value'),
        'value_amount_depreciation': fields.float('Amount Depreciation', readonly=True,
                                                  states={'draft': [('readonly', False)]}),
        'prorata': fields.boolean('Prorata Temporis', readonly=True, states={'draft': [('readonly', False)]},
                                  help='Indicates that the first depreciation entry for this asset have to be done from the purchase date instead of the first January'),
        'salvage_value': fields.float('Salvage value', digits_compute=dp.get_precision('Account'),
                                      help="It is the amount you plan to have that you cannot depreciate.",
                                      readonly=True,
                                      states={'draft': [('readonly', False)], 'idler': [('readonly', True)]}),
        'depreciation_date': fields.date("Depreciation date", required=False,
                                         states={'open': [('readonly', False)], 'idler': [('readonly', True)]}),
        'bigger_permanence_asset': fields.integer('bigger', size=6, help='Asset with greater permanence'),
        'state': fields.selection([('draft', 'Draft'), ('open', 'In use'), ('idler', 'Idler'), ('close', 'Close')],
                                  'State', required=True,
                                  help="When an asset is created, the state is 'Draft'.\n" \
                                       "If the asset is confirmed, the state goes in 'In use' and the depreciation lines can be posted in the accounting.\n" \
                                       "You can manually close an asset when the depreciation is over. If the last line of depreciation is posted, the asset automatically goes in that state."),
        'account_asset_asset_ids': fields.one2many('account.asset.asset', 'asset_module_id', 'Asset'),
        'category_id': fields.many2one('account.asset.category', 'Asset category the Module', readonly=True, domain="[('internal_type', '!=', 'view')]",
                                       help='Represents the category to which the asset belongs'),
        'depreciation_line_ids': fields.one2many('account.asset.depreciation.line', 'asset_module_id', 'Depreciation Lines',
                                                 readonly=True, states={'draft': [('readonly', False)],
                                                                        'open': [('readonly', False)]}),
        'history_ids': fields.one2many('account.asset.history', 'asset_module_id', 'History'),
        'asset_module_control_ids': fields.one2many('df.asset.control', 'asset_module_id', 'Asset Control List'),
        'company_id': fields.many2one('res.company', 'Company',readonly=True,
                                      states={'draft': [('readonly', False)], 'idler': [('readonly', True)]},
                                      help='Company to which belongs the asset'),
        'currency_id': fields.many2one('res.currency', 'Currency', readonly=True,
                                       states={'draft': [('readonly', False)], 'idler': [('readonly', True)]}),
        'partner_id': fields.many2one('res.partner', 'Partner', readonly=True,
                                      states={'draft': [('readonly', False)], 'idler': [('readonly', True)]}),
        'initial_load_id': fields.many2one('df.initial.load.asset', 'Initial Load'),
        'is_initial_load': fields.boolean('Initial load is'),
        'tec_state': fields.many2one('df.technical.state', 'State technical asset'),
        'old_tec_state': fields.integer('technical state'),
        'old_depreciation_date': fields.date('depreciation date'),
        'old_area': fields.integer('area'),
        'old_receiver_name': fields.integer('receiver_name'),
        'old_company_id': fields.integer('company'),
        'old_purchase_date': fields.date('purchase date'),
        'old_purchase_value': fields.float('purchase value', digits_compute=dp.get_precision('Account')),
        'low_amount': fields.integer('Amount of active low'),
        'open_asset_is': fields.boolean('Some asset module is running'),
        'date_high': fields.datetime('High date', readonly=True),
        'date_low': fields.datetime('Low date', readonly=True),
        #'asset_module_monthy_depreciation': fields.many2one('df.monthly.depreciation.entries', 'Asset Module Depreciation Monthly',required=True),
        'asset_module_general_report': fields.one2many('df_asset.general.reports', 'asset_module_report', 'Asset Module Depreciation Mensual Report ')
    }
    _constraints = [
        (_check_code_asset, "The inventory number already exists in the company!", ['code', 'company_id']),
    ]

    def onchange_account_asset_asset_ids(self, cr, uid, ids, account_asset_asset_ids, bigger_permanence_asset, code,context=None):
        res = {'value': {}}
        account_asset_asset_obj = self.pool.get('account.asset.asset')
        bigger_permanence = False
        asset_is_open = False
        for account_asset_asset_id in account_asset_asset_ids:
            account_asset_asset = account_asset_asset_obj.browse(cr, uid, account_asset_asset_id[1], context=context)
            if account_asset_asset.state == 'open':
                asset_is_open =  True
        for account_asset_asset_id in account_asset_asset_ids:
            if account_asset_asset_id[2]:
                if account_asset_asset_id[2].get('bigger_permanence',False):
                    if bigger_permanence_asset and bigger_permanence_asset != account_asset_asset_id[1]:
                        account_asset_asset_id[2]['bigger_permanence'] = False
                        warning = {'title': _('Warning!'),
                               'message': _('This selected asset with greater permanence.')
                        }
                        res['warning'] = warning
                        res['value']['account_asset_asset_ids'] = account_asset_asset_ids
                        return res
                    elif bigger_permanence_asset and bigger_permanence_asset != account_asset_asset_id[1]:
                        bigger_permanence = True
                    else:
                        bigger_permanence = True
                        if not bigger_permanence_asset:
                            res['value']['bigger_permanence_asset']= account_asset_asset_id[1]
                            account_asset_asset = account_asset_asset_obj.browse(cr, uid, account_asset_asset_id[1], context=context)
                            account_asset_asset_obj.write(cr, uid, account_asset_asset_id[1], {'bigger_permanence': True}, context=context)
                            if not asset_is_open:
                                res['value']['category_id'] = account_asset_asset.category_id.id
                                if code:
                                    if self._check_code_asset_module(cr, uid, ids, account_asset_asset.category_id.code + '-' + code,context):
                                        res['value']['inventory_number'] = account_asset_asset.category_id.code + '-' + code
                                    else:
                                        warning = {'title': _('Warning!'),
                                               'message': _('Ya existe el numero de inventario por lo que no se modificara el numero de inventario del codigo')
                                        }
                                        res['warning'] = warning
                                else:
                                    res['value']['inventory_number'] = account_asset_asset.category_id.code + '-'
                #elif not account_asset_asset_id[2].get('bigger_permanence',True):
                #    if bigger_permanence_asset and bigger_permanence_asset != account_asset_asset_id[1]:
                #        bigger_permanence = True
                else:
                    account_asset_asset = account_asset_asset_obj.browse(cr, uid, account_asset_asset_id[1], context=context)
                    if account_asset_asset.bigger_permanence:
                        account_asset_asset_obj.write(cr, uid, account_asset_asset_id[1], {'bigger_permanence': False}, context=context)
        if not bigger_permanence:
            res['value']['bigger_permanence_asset']= False
        res['value']['account_asset_asset_ids'] = account_asset_asset_ids

        return res

    def onchange_code(self, cr, uid, ids, category_id, code, is_initial_load, context=None):
        res = {'value': {}}
        if not code:
            code = ''
        asset_category_obj = self.pool.get('account.asset.category')
        account_asset_asset_obj = self.pool.get('account.asset.asset')
        if category_id:
            category_obj = asset_category_obj.browse(cr, uid, category_id, context=context)
            account_asset_asset_ids = False
            asset_module_ids = False
            account_asset_asset_ids = account_asset_asset_obj.search(cr, uid, [('category_id','=',category_id),
                                    ('code','=',code),('state','in',('draft','open','idler')),('asset_module_id', '=', False)], context=context)
            asset_module_ids = self.search(cr, uid, [('category_id','=',category_id),
                                        ('code','=',code),('state','in',('draft','open','idler'))], context=context)
            #account_asset_asset_ids = account_asset_asset_obj.search(cr, uid, [('category_id','=',category_id),
            #                                        ('code','=',code),('state','in',('open','idler'))], context=context)
            #asset_module_ids = account_asset_asset_obj.search(cr, uid, [('category_id','=',category_id),
            #                                        ('code','=',code),('state','in',('open','idler'))], context=context)
            if asset_module_ids or account_asset_asset_ids:
                res['value'] = {
                'inventory_number': category_obj.code + '-',
                'code': False,
                }
                warning = {'title': _('Warning!'),
                               'message': _('There is already the number of inventory so you do not modify the code number of stock.')
                        }
                res['warning'] = warning
            else:
                res['value'] = {
                    'inventory_number': category_obj.code + '-' + code,
                }
        return res

    def onchange_area(self, cr, uid, ids, area_id, context=None):
        res = {'value': {}, 'domain': {}}
        asset_area_obj = self.pool.get('df.resp.area')
        employee_ids = []
        if area_id:
            area_obj = asset_area_obj.browse(cr, uid, area_id, context=context)
            # Para que solo sea responsable del activo el responsable de un área
            employee_ids.append(area_obj.responsible.id)
            #for employee in area_obj.employee_ids:
            #    employee_ids.append(employee.id)
            #res['value']['receiver_name'] = False
            res['value']['receiver_name'] = area_obj.responsible.id
            res['domain']['receiver_name'] = [('id', 'in', (employee_ids))]
        return res

    def value_basic_depreciation_asset(self, cr, uid, asset_module, asset_finish, depreciation_date, context=None):
        depreciation_lin_obj = self.pool.get('account.asset.depreciation.line')
        list = {'amount':0.0,'cant_asset':0,'list_asset':[],'purchase_value_list_asset':0.0}
        for asset in asset_module.account_asset_asset_ids:
            depreciation_line = depreciation_lin_obj.search(cr, uid, [('depreciation_date', '=', depreciation_date),('asset_id', '=' , asset.id)])
            if depreciation_line and asset.state == 'open' and asset.id not in asset_finish:
                list['amount'] += depreciation_lin_obj.browse(cr, uid, depreciation_line, context=context)[0].amount
                list['cant_asset'] += 1
                list['list_asset'].append(asset)
                list['purchase_value_list_asset'] += asset.purchase_value
            elif not depreciation_line and asset.state == 'open':
                depreciation_lines_old_ids = depreciation_lin_obj.search(cr, uid, [('depreciation_date', '<', depreciation_date), ('asset_id', '=', asset.id)],order='depreciation_date desc')
                if depreciation_lines_old_ids:
                    depreciation_lines_old = depreciation_lin_obj.browse(cr, uid, depreciation_lines_old_ids[0], context=context)
                    if depreciation_lines_old.remaining_value > 0.0:
                        list['amount'] += depreciation_lines_old.amount
                        list['cant_asset'] += 1
                        list['list_asset'].append(asset)
                        list['purchase_value_list_asset'] += asset.purchase_value
        return list

    def create_depreciation_asset(self, cr, uid, depreciation_lines_old, depreciation_month_asset, asset,
                                  residual_amount, depreciated_value, depreciation_date, context=None):
        depreciation_lin_obj = self.pool.get('account.asset.depreciation.line')
        name_list = depreciation_lines_old.name.split('/')
        vals = {
            'amount': depreciation_month_asset,
            'asset_id': asset.id,
            'asset_or_module': asset.category_id.name + '/' + asset.name + '-' + asset.code,
            'sequence': depreciation_lines_old.sequence + 1,
            'name': name_list[0] + '/' + str(int(name_list[1]) + 1),
            'remaining_value': residual_amount,
            'depreciated_value': depreciated_value,
            'depreciation_date': depreciation_date,
            'company_id': depreciation_lines_old.company_id.id,
            'company_code': depreciation_lines_old.company_code,
            'inventory_number': depreciation_lines_old.inventory_number,
            'purchase_value': depreciation_lines_old.purchase_value,
            #'close_date': asset_module.close_date,
            'depreciation_tax': depreciation_lines_old.depreciation_tax,
            'is_check':False
        }
        depreciation_line_1 = depreciation_lin_obj.create(cr, uid, vals, context=context)
        return depreciation_line_1

    def month_depreciation_finish(self, cr, uid, list_basic_asset, depreciation_date,context):
        finish = {'depreciation_date_finish': [], 'asset_finish' : []}
        depreciation_lin_obj = self.pool.get('account.asset.depreciation.line')
        cant_asset = list_basic_asset['cant_asset']
        list_asset = list_basic_asset['list_asset']

        i = 0
        depreciation_month_asset_acum = 0
        while i < cant_asset:
            asset = list_asset[i]

            depreciation_lines = depreciation_lin_obj.search(cr, uid, [('depreciation_date', '=', depreciation_date), ('asset_id', '=', asset.id)])
            depreciation_lines_old_ids = depreciation_lin_obj.search(cr, uid, [('depreciation_date', '<', depreciation_date), ('asset_id', '=', asset.id)],order='depreciation_date desc')
            if depreciation_lines:
                depreciation_line_1 = depreciation_lin_obj.browse(cr, uid, depreciation_lines, context=context)
                depreciation_lin_obj.unlink(cr, uid, depreciation_lines, context=context)
            depreciation_lines_old = depreciation_lin_obj.browse(cr, uid, depreciation_lines_old_ids[0], context=context)

            value_residual = depreciation_lines_old.remaining_value
            depreciation_month_asset = value_residual
            residual_amount = value_residual - depreciation_month_asset
            depreciated_value = (asset.purchase_value - asset.salvage_value) - (
            residual_amount + depreciation_month_asset)
            finish['depreciation_date_finish'].append(depreciation_date)
            finish['asset_finish'].append(asset.id)
            depreciation_month_asset_acum += depreciation_month_asset
            depreciation_line_1 = self.create_depreciation_asset(cr, uid, depreciation_lines_old,
                                        depreciation_month_asset, asset,residual_amount, depreciated_value,
                                        depreciation_date, context)
            i += 1
        return finish

    def amount_less_depreciation_amount(self, cr, uid, asset_module, depreciation_date, amount_precision,
                                        depreciation_month, context):
        depreciation_lin_obj = self.pool.get('account.asset.depreciation.line')

        finish = {'depreciation_date_finish': [], 'asset_finish' : []}

        cant_asset_1 = 0
        purchase_value_list_asset = 0
        amount = 0
        list_asset = []
        depreciation_date_after = (datetime.strptime(depreciation_date, '%Y-%m-%d') + relativedelta(months=+asset_module.method_period)).strftime('%Y-%m-%d')
        for asset in asset_module.account_asset_asset_ids:
            depreciation_line_1 = depreciation_lin_obj.search(cr, uid, [('depreciation_date', '=', depreciation_date_after),('asset_id', '=' , asset.id)])
            if asset.state == 'open':
                if depreciation_line_1:
                    purchase_value_list_asset += asset.purchase_value
                    cant_asset_1 += 1
                    list_asset.append(asset)
                else:
                    depreciation_line = depreciation_lin_obj.search(cr, uid, [('depreciation_date', '=', depreciation_date),('asset_id', '=' , asset.id)])
                    amount += depreciation_lin_obj.browse(cr, uid, depreciation_line, context=context)[0].amount
        depreciation_month_1 = depreciation_month - amount
        i = 0
        depreciation_month_asset_acum = 0
        while i < cant_asset_1:
            asset = list_asset[i]
            if not i == cant_asset_1 - 1:
                depreciation_tax = asset.purchase_value * 100 / purchase_value_list_asset
                depreciation_month_asset = round(depreciation_month_1 * depreciation_tax / 100,amount_precision)
            else:
                depreciation_month_asset = depreciation_month_1 - depreciation_month_asset_acum

            depreciation_lines = depreciation_lin_obj.search(cr, uid, [('depreciation_date', '=', depreciation_date), ('asset_id', '=', asset.id)])
            depreciation_lines_old_ids = depreciation_lin_obj.search(cr, uid, [('depreciation_date', '<', depreciation_date), ('asset_id', '=', asset.id)],order='depreciation_date desc')
            if depreciation_lines:
                depreciation_line_1 = depreciation_lin_obj.browse(cr, uid, depreciation_lines, context=context)
                depreciation_lin_obj.unlink(cr, uid, depreciation_lines, context=context)
            depreciation_lines_old = depreciation_lin_obj.browse(cr, uid, depreciation_lines_old_ids[0], context=context)

            value_residual = depreciation_lines_old.remaining_value
            residual_amount = value_residual - depreciation_month_asset
            depreciated_value = (asset.purchase_value - asset.salvage_value) - (
                residual_amount + depreciation_month_asset)
            if value_residual < depreciation_month_asset:
                depreciation_month_asset = value_residual
                residual_amount = value_residual - depreciation_month_asset
                depreciated_value = (asset.purchase_value - asset.salvage_value) - (
                residual_amount + depreciation_month_asset)
                finish['depreciation_date_finish'].append(depreciation_date)
                finish['asset_finish'].append(asset.id)
            depreciation_month_asset_acum += depreciation_month_asset

            depreciation_line_1 = self.create_depreciation_asset(cr, uid, depreciation_lines_old,
                                    depreciation_month_asset, asset,residual_amount, depreciated_value,
                                    depreciation_date, context)
            i += 1
        return finish
        # condition_value -= depreciation_month
    def cant_asset_fully_depreciated(self, cr, uid, list_basic_asset, depreciation_date, amount_precision,
                                        depreciation_month, context):
        depreciation_lin_obj = self.pool.get('account.asset.depreciation.line')
        finish = {'depreciation_date_finish': [], 'asset_finish': []}

        cant_asset = list_basic_asset['cant_asset']
        list_asset = list_basic_asset['list_asset']

        purchase_value_list_asset = list_basic_asset['purchase_value_list_asset']

        i = 0
        depreciation_month_asset_acum = 0
        while i < cant_asset:
            asset = list_asset[i]
            if not i == cant_asset - 1:
                depreciation_tax = asset.purchase_value * 100 / purchase_value_list_asset
                depreciation_month_asset = round(depreciation_month * depreciation_tax/100,amount_precision)
            else:
                depreciation_month_asset = depreciation_month - depreciation_month_asset_acum

            depreciation_lines = depreciation_lin_obj.search(cr, uid, [('depreciation_date', '=', depreciation_date), ('asset_id', '=', asset.id)])
            depreciation_lines_old_ids = depreciation_lin_obj.search(cr, uid, [('depreciation_date', '<', depreciation_date), ('asset_id', '=', asset.id)],order='depreciation_date desc',limit = 1)
            if depreciation_lines:
                depreciation_line_1 = depreciation_lin_obj.browse(cr, uid, depreciation_lines, context=context)
                depreciation_lin_obj.unlink(cr, uid, depreciation_lines, context=context)
            depreciation_lines_old = depreciation_lin_obj.browse(cr, uid, depreciation_lines_old_ids[0], context=context)

            value_residual = depreciation_lines_old.remaining_value
            residual_amount = value_residual - depreciation_month_asset
            depreciated_value = (asset.purchase_value - asset.salvage_value) - (
                residual_amount + depreciation_month_asset)
            if value_residual < depreciation_month_asset:
                depreciation_month_asset = value_residual
                residual_amount = value_residual - depreciation_month_asset
                depreciated_value = (asset.purchase_value - asset.salvage_value) - (
                residual_amount + depreciation_month_asset)
                finish['depreciation_date_finish'].append(depreciation_date)
                finish['asset_finish'].append(asset.id)
            depreciation_month_asset_acum += depreciation_month_asset

            depreciation_line_1 = self.create_depreciation_asset(cr, uid, depreciation_lines_old,
                                        depreciation_month_asset, asset,residual_amount, depreciated_value,
                                        depreciation_date, context)

            i += 1
        return finish

    def recalculed_line_asset_module(self, cr, uid, asset_module, purchase_value, value_amount_depreciation, context=None):

        amount_precision = dp.get_precision('Account')(cr)[1]
        depreciation_lin_obj = self.pool.get('account.asset.depreciation.line')

        depreciation_line_posted_module_ids = depreciation_lin_obj.search(cr, uid, [('asset_module_id', '=', asset_module.id),('move_id', '!=', False)],order='depreciation_date desc')
        if depreciation_line_posted_module_ids:
            depreciation_line_posted_module = depreciation_lin_obj.browse(cr, uid, depreciation_line_posted_module_ids, context=context)
            depreciation_date = (datetime.strptime(depreciation_line_posted_module[0].depreciation_date, '%Y-%m-%d') + relativedelta(months=+asset_module.method_period)).strftime('%Y-%m-%d')
        else:
            depreciation_date = datetime.strptime(asset_module.depreciation_date, '%Y-%m-%d')
            depreciation_date = datetime(depreciation_date.year,depreciation_date.month,1).strftime('%Y-%m-%d')


        depreciation_date_finish = []
        asset_finish = []
        depreciation_month = 0
        cant_asset_open = 0
        for asset in asset_module.account_asset_asset_ids:
            if asset.state == 'open':
                depreciation_tax_value = round(asset.purchase_value * asset_module.depreciation_tax/1200,amount_precision)
                depreciation_month += depreciation_tax_value
                cant_asset_open +=1
        number_line = (purchase_value - value_amount_depreciation)/depreciation_month
        if number_line % 1 < 0.5 and number_line % 1 > 0:
            number_line = round((purchase_value - value_amount_depreciation)/depreciation_month) + 1
        else:
            number_line = round((purchase_value - value_amount_depreciation)/depreciation_month)

        while number_line > 0:
            list_basic_asset = self.value_basic_depreciation_asset(cr, uid, asset_module, asset_finish, depreciation_date, context)
            amount = list_basic_asset['amount']
            cant_asset = list_basic_asset['cant_asset']
            list_asset = list_basic_asset['list_asset']
            purchase_value_list_asset = list_basic_asset['purchase_value_list_asset']

            #for asset in asset_module.account_asset_asset_ids:
            #    depreciation_line = depreciation_lin_obj.search(cr, uid, [('depreciation_date', '=', depreciation_date),('asset_id', '=' , asset.id)])
            #    if depreciation_line and asset.state == 'open' and asset.id not in asset_finish:
            #        amount += depreciation_lin_obj.browse(cr, uid, depreciation_line, context=context)[0].amount
            #        cant_asset += 1
            #        list_asset.append(asset)
            #        purchase_value_list_asset += asset.purchase_value
            #    elif not depreciation_line and asset.state == 'open':
            #        depreciation_lines_old_ids = depreciation_lin_obj.search(cr, uid, [('depreciation_date', '<', depreciation_date), ('asset_id', '=', asset.id)],order='depreciation_date desc')
            #        if depreciation_lines_old_ids:
            #            depreciation_lines_old = depreciation_lin_obj.browse(cr, uid, depreciation_lines_old_ids[0], context=context)
            #            if depreciation_lines_old.remaining_value > 0.0:
            #                amount += depreciation_lines_old.amount
            #                cant_asset += 1
            #                list_asset.append(asset)
            #                purchase_value_list_asset += asset.purchase_value


            if number_line == 1:
                #depreciation_month = purchase_value - value_amount_depreciation
                #i = 0
                #depreciation_month_asset_acum = 0
                #while i < cant_asset:
                #    asset = list_asset[i]
                #
                #    depreciation_lines = depreciation_lin_obj.search(cr, uid, [('depreciation_date', '=', depreciation_date), ('asset_id', '=', asset.id)])
                #    depreciation_lines_old_ids = depreciation_lin_obj.search(cr, uid, [('depreciation_date', '<', depreciation_date), ('asset_id', '=', asset.id)],order='depreciation_date desc')
                #    if depreciation_lines:
                #        depreciation_line_1 = depreciation_lin_obj.browse(cr, uid, depreciation_lines, context=context)
                #        depreciation_lin_obj.unlink(cr, uid, depreciation_lines, context=context)
                #    depreciation_lines_old = depreciation_lin_obj.browse(cr, uid, depreciation_lines_old_ids[0], context=context)
                #
                #    value_residual = depreciation_lines_old.remaining_value
                #    depreciation_month_asset = value_residual
                #    residual_amount = value_residual - depreciation_month_asset
                #    depreciated_value = (asset.purchase_value - asset.salvage_value) - (
                #    residual_amount + depreciation_month_asset)
                #    depreciation_date_finish.append(depreciation_date)
                #    asset_finish.append(asset.id)
                #    depreciation_month_asset_acum += depreciation_month_asset
                    #name_list = depreciation_lines_old.name.split('/')
                    #vals = {
                    #    'amount': depreciation_month_asset,
                    #    'asset_id': asset.id,
                    #    'sequence': depreciation_lines_old.sequence + 1,
                    #    'name': name_list[0] + '/' + str(int(name_list[1]) + 1),
                    #    'remaining_value': residual_amount,
                    #    'depreciated_value': depreciated_value,
                    #    'depreciation_date': depreciation_date,
                    #    'company_id': depreciation_lines_old.company_id.id,
                    #    'company_code': depreciation_lines_old.company_code,
                    #    'inventory_number': depreciation_lines_old.inventory_number,
                    #    'purchase_value': depreciation_lines_old.purchase_value,
                    #    #'close_date': asset_module.close_date,
                    #    'depreciation_tax': depreciation_lines_old.depreciation_tax,
                    #    'is_check':False
                    #}
                    #depreciation_line_1 = self.create_depreciation_asset(cr, uid, depreciation_lines_old,
                    #                    depreciation_month_asset, asset,residual_amount, depreciated_value,
                    #                    depreciation_date, context)
                    #depreciation_line_1 = depreciation_lin_obj.create(cr, uid, vals, context=context)
                    #i += 1
                finish = self.month_depreciation_finish(cr, uid,list_basic_asset, depreciation_date,context)
                for depreciation_date_finish1 in finish['depreciation_date_finish']:
                    depreciation_date_finish.append(depreciation_date_finish1)
                for asset_finish1 in finish['asset_finish']:
                    asset_finish.append(asset_finish1)

                number_line -= 1

            elif cant_asset == cant_asset_open and amount < depreciation_month:
                #cant_asset_1 = 0
                #purchase_value_list_asset = 0
                #amount = 0
                #list_asset = []
                #depreciation_date_after = (datetime.strptime(depreciation_date, '%Y-%m-%d') + relativedelta(months=+asset_module.method_period)).strftime('%Y-%m-%d')
                #for asset in asset_module.account_asset_asset_ids:
                #    depreciation_line_1 = depreciation_lin_obj.search(cr, uid, [('depreciation_date', '=', depreciation_date_after),('asset_id', '=' , asset.id)])
                #    if asset.state == 'open':
                #        if depreciation_line_1:
                #            purchase_value_list_asset += asset.purchase_value
                #            cant_asset_1 += 1
                #            list_asset.append(asset)
                #        else:
                #            depreciation_line = depreciation_lin_obj.search(cr, uid, [('depreciation_date', '=', depreciation_date),('asset_id', '=' , asset.id)])
                #            amount += depreciation_lin_obj.browse(cr, uid, depreciation_line, context=context)[0].amount
                #depreciation_month_1 = depreciation_month - amount
                #i = 0
                #depreciation_month_asset_acum = 0
                #while i < cant_asset_1:
                #    asset = list_asset[i]
                #    if not i == cant_asset_1 - 1:
                #        depreciation_tax = asset.purchase_value * 100 / purchase_value_list_asset
                #        depreciation_month_asset = round(depreciation_month_1 * depreciation_tax / 100,amount_precision)
                #    else:
                #        depreciation_month_asset = depreciation_month_1 - depreciation_month_asset_acum
                #
                #    depreciation_lines = depreciation_lin_obj.search(cr, uid, [('depreciation_date', '=', depreciation_date), ('asset_id', '=', asset.id)])
                #    depreciation_lines_old_ids = depreciation_lin_obj.search(cr, uid, [('depreciation_date', '<', depreciation_date), ('asset_id', '=', asset.id)],order='depreciation_date desc')
                #    if depreciation_lines:
                #        depreciation_line_1 = depreciation_lin_obj.browse(cr, uid, depreciation_lines, context=context)
                #        depreciation_lin_obj.unlink(cr, uid, depreciation_lines, context=context)
                #    depreciation_lines_old = depreciation_lin_obj.browse(cr, uid, depreciation_lines_old_ids[0], context=context)
                #
                #    value_residual = depreciation_lines_old.remaining_value
                #    residual_amount = value_residual - depreciation_month_asset
                #    depreciated_value = (asset.purchase_value - asset.salvage_value) - (
                #        residual_amount + depreciation_month_asset)
                #    if value_residual < depreciation_month_asset:
                #        depreciation_month_asset = value_residual
                #        residual_amount = value_residual - depreciation_month_asset
                #        depreciated_value = (asset.purchase_value - asset.salvage_value) - (
                #        residual_amount + depreciation_month_asset)
                #        depreciation_date_finish.append(depreciation_date)
                #        asset_finish.append(asset.id)
                #    depreciation_month_asset_acum += depreciation_month_asset
                    #name_list = depreciation_lines_old.name.split('/')
                    #vals = {
                    #    'amount': depreciation_month_asset,
                    #    'asset_id': asset.id,
                    #    'sequence': depreciation_lines_old.sequence + 1,
                    #    'name': name_list[0] + '/' + str(int(name_list[1]) + 1),
                    #    'remaining_value': residual_amount,
                    #    'depreciated_value': depreciated_value,
                    #    'depreciation_date': depreciation_date,
                    #    'company_id': depreciation_lines_old.company_id.id,
                    #    'company_code': depreciation_lines_old.company_code,
                    #    'inventory_number': depreciation_lines_old.inventory_number,
                    #    'purchase_value': depreciation_lines_old.purchase_value,
                    #    #'close_date': asset_module.close_date,
                    #    'depreciation_tax': depreciation_lines_old.depreciation_tax,
                    #    'is_check':False
                    #}
                    #depreciation_line_1 = depreciation_lin_obj.create(cr, uid, vals, context=context)
                    #depreciation_line_1 = self.create_depreciation_asset(cr, uid, depreciation_lines_old,
                    #                    depreciation_month_asset, asset,residual_amount, depreciated_value,
                    #                    depreciation_date, context)
                    #i += 1
                # condition_value -= depreciation_month
                finish = self.amount_less_depreciation_amount(cr, uid, asset_module, depreciation_date, amount_precision,
                                    depreciation_month, context)
                for depreciation_date_finish1 in finish['depreciation_date_finish']:
                    depreciation_date_finish.append(depreciation_date_finish1)
                for asset_finish1 in finish['asset_finish']:
                    asset_finish.append(asset_finish1)

                number_line -= 1
            elif cant_asset < cant_asset_open:
                #i = 0
                #depreciation_month_asset_acum = 0
                #while i < cant_asset:
                #    asset = list_asset[i]
                #    if not i == cant_asset - 1:
                #        depreciation_tax = asset.purchase_value * 100 / purchase_value_list_asset
                #        depreciation_month_asset = round(depreciation_month * depreciation_tax/100,amount_precision)
                #    else:
                #        depreciation_month_asset = depreciation_month - depreciation_month_asset_acum
                #
                #    depreciation_lines = depreciation_lin_obj.search(cr, uid, [('depreciation_date', '=', depreciation_date), ('asset_id', '=', asset.id)])
                #    depreciation_lines_old_ids = depreciation_lin_obj.search(cr, uid, [('depreciation_date', '<', depreciation_date), ('asset_id', '=', asset.id)],order='depreciation_date desc',limit = 1)
                #    if depreciation_lines:
                #        depreciation_line_1 = depreciation_lin_obj.browse(cr, uid, depreciation_lines, context=context)
                #        depreciation_lin_obj.unlink(cr, uid, depreciation_lines, context=context)
                #    depreciation_lines_old = depreciation_lin_obj.browse(cr, uid, depreciation_lines_old_ids[0], context=context)
                #
                #    value_residual = depreciation_lines_old.remaining_value
                #    residual_amount = value_residual - depreciation_month_asset
                #    depreciated_value = (asset.purchase_value - asset.salvage_value) - (
                #        residual_amount + depreciation_month_asset)
                #    if value_residual < depreciation_month_asset:
                #        depreciation_month_asset = value_residual
                #        residual_amount = value_residual - depreciation_month_asset
                #        depreciated_value = (asset.purchase_value - asset.salvage_value) - (
                #        residual_amount + depreciation_month_asset)
                #        depreciation_date_finish.append(depreciation_date)
                #        asset_finish.append(asset.id)
                #    depreciation_month_asset_acum += depreciation_month_asset
                    #name_list = depreciation_lines_old.name.split('/')
                    #vals = {
                    #    'amount': depreciation_month_asset,
                    #    'asset_id': asset.id,
                    #    'sequence': depreciation_lines_old.sequence + 1,
                    #    'name': name_list[0] + '/' + str(int(name_list[1]) + 1),
                    #    'remaining_value': residual_amount,
                    #    'depreciated_value': depreciated_value,
                    #    'depreciation_date': depreciation_date,
                    #    'company_id': depreciation_lines_old.company_id.id,
                    #    'company_code': depreciation_lines_old.company_code,
                    #    'inventory_number': depreciation_lines_old.inventory_number,
                    #    'purchase_value': depreciation_lines_old.purchase_value,
                    #    #'close_date': asset_module.close_date,
                    #    'depreciation_tax': depreciation_lines_old.depreciation_tax,
                    #    'is_check':False
                    #}
                    #depreciation_line_1 = depreciation_lin_obj.create(cr, uid, vals, context=context)
                    #depreciation_line_1 = self.create_depreciation_asset(cr, uid, depreciation_lines_old,
                    #                    depreciation_month_asset, asset,residual_amount, depreciated_value,
                    #                    depreciation_date, context)
                    #i += 1
                # condition_value -= depreciation_month_asset_acum
                finish = self.cant_asset_fully_depreciated(cr, uid, list_basic_asset, depreciation_date, amount_precision,
                                        depreciation_month, context)
                for depreciation_date_finish1 in finish['depreciation_date_finish']:
                    depreciation_date_finish.append(depreciation_date_finish1)
                for asset_finish1 in finish['asset_finish']:
                    asset_finish.append(asset_finish1)

                number_line -= 1
            else:
                # condition_value -= depreciation_month
                number_line -= 1
            depreciation_date = (datetime.strptime(depreciation_date, '%Y-%m-%d') + relativedelta(months=+asset_module.method_period)).strftime('%Y-%m-%d')
        i = 0
        while i < len(asset_finish):
            depreciation_lines = depreciation_lin_obj.search(cr, uid, [('depreciation_date', '>', depreciation_date_finish[i]), ('asset_id', '=', asset_finish[i])])
            if depreciation_lines:
                depreciation_lin_obj.unlink(cr, uid, depreciation_lines, context=context)
            i += 1
        return True

    def validate_module_asset_confirm(self, cr, uid, ids, asset_id, date_high, context=None):
        asset_obj = self.pool.get('account.asset.asset')
        depreciation_lin_obj = self.pool.get('account.asset.depreciation.line')
        asset_module = self.browse(cr, uid, ids, context)
        asset = asset_obj.browse(cr, uid, asset_id, context)
        is_open = True
        for account_asset_asset in asset_module.account_asset_asset_ids:
            if account_asset_asset.state == 'draft':
                is_open =False
        purchase_value = asset_module.purchase_value + asset.purchase_value
        value_amount_depreciation = asset_module.value_amount_depreciation + asset.value_amount_depreciation
        open_asset_is = True
        self.write(cr, uid, ids, {'purchase_value':purchase_value,'value_amount_depreciation':value_amount_depreciation,
                                  'open_asset_is':open_asset_is}, context)
        if is_open == True:
            if not asset_module.state == 'open':
                # self.write(cr, uid, ids, {'state':'open','open_asset_is':False,'low_amount':0,'date_high':date_high}, context)
                self.write(cr, uid, ids, {'state':'open','open_asset_is':False,'date_high':date_high}, context)
                month_depreciation_entries_obj = self.pool.get('df.monthly.depreciation.entries')
                month_depreciation_entries_obj.create(cr, uid, {'asset_module_id':asset.asset_module_id.id,'date_high': asset.asset_module_id.date_high}, context)

            for account_asset_asset in asset_module.account_asset_asset_ids:
                if asset_module.depreciation_tax != account_asset_asset.depreciation_tax:
                    asset_obj.write(cr,uid,asset.id,{'depreciation_tax':asset_module.depreciation_tax})
                if account_asset_asset.initial_load_id:
                    asset_obj.compute_depreciation_board(cr, uid, [account_asset_asset.id], account_asset_asset.purchase_value - account_asset_asset.value_amount_depreciation, context=context)
                else:
                    asset_obj.compute_depreciation_board(cr, uid, [account_asset_asset.id], False, context=context)
            if asset_module.value_amount_depreciation:
                depreciation_line_posted_module_ids = depreciation_lin_obj.search(cr, uid, [('asset_module_id', '=', asset_module.id),('move_id', '!=', False)],order='depreciation_date desc')
                if depreciation_line_posted_module_ids:
                    depreciation_line_posted_module = depreciation_lin_obj.browse(cr, uid, depreciation_line_posted_module_ids, context=context)
                    depreciation_date = (datetime.strptime(depreciation_line_posted_module[0].depreciation_date, '%Y-%m-%d') + relativedelta(months=+asset_module.method_period)).strftime('%Y-%m-%d')
                else:
                    depreciation_date = asset_module.depreciation_date
                method_end = self.method_end(cr, uid, asset_module, depreciation_date, asset_module.depreciation_tax, purchase_value, value_amount_depreciation, context)
                self.write(cr, uid, ids, {'method_end': method_end}, context)

            self.recalculed_line_asset_module(cr, uid, asset_module, purchase_value, value_amount_depreciation, context)
            self.compute_depreciation_board(cr, uid, [asset_module.id],
                        purchase_value - value_amount_depreciation, context=context)
        return True

    def validate_module_asset_unlink(self, cr, uid, ids, asset_id, date_low, context=None):
        asset_obj = self.pool.get('account.asset.asset')
        depreciation_lin_obj = self.pool.get('account.asset.depreciation.line')
        asset_module = self.browse(cr, uid, ids, context)
        asset = asset_obj.browse(cr, uid, asset_id, context)
        purchase_value = asset_module.purchase_value - asset.purchase_value
        value_amount_depreciation = asset_module.value_amount_depreciation - asset.value_amount_depreciation
        # low_amount = asset_module.low_amount + 1
        is_close =True
        depreciation_date = asset_module.depreciation_date
        depreciation_line_posted_module_ids = depreciation_lin_obj.search(cr, uid, [('asset_module_id', '=', asset_module.id),('move_id', '!=', False)],order='depreciation_date desc')
        if depreciation_line_posted_module_ids:
            depreciation_line_posted_module = depreciation_lin_obj.browse(cr, uid, depreciation_line_posted_module_ids, context=context)
            depreciation_date = (datetime.strptime(depreciation_line_posted_module[0].depreciation_date, '%Y-%m-%d') + relativedelta(months=+asset_module.method_period)).strftime('%Y-%m-%d')
        method_end = asset_module.method_end
        if purchase_value > 0.0:
            method_end = self.method_end(cr, uid, asset_module, depreciation_date, asset_module.depreciation_tax, purchase_value, value_amount_depreciation, context)
        # self.write(cr, uid, ids, {'purchase_value':purchase_value,'value_amount_depreciation':value_amount_depreciation,
        #                           'low_amount':low_amount, 'method_end':method_end}, context)
        self.write(cr, uid, ids, {'purchase_value':purchase_value,'value_amount_depreciation':value_amount_depreciation,'method_end':method_end}, context)
        # asset_origin = asset_obj.search(cr, uid, [('origin_asset_link_module', '=', asset.id)])
        # if asset_origin:
        #     asset_obj.write(cr, uid, asset.id, {'is_module':False}, context)
        # if purchase_value != value_amount_depreciation:
        #     self.compute_depreciation_board(cr, uid, [asset_module.id],
        #             purchase_value - value_amount_depreciation, context=context)
        if asset_module.state == 'open' and asset_module.value_amount_depreciation and purchase_value != value_amount_depreciation:
            self.recalculed_line_asset_module(cr, uid, asset_module, purchase_value, value_amount_depreciation, context)
        if purchase_value != value_amount_depreciation:
            self.compute_depreciation_board(cr, uid, [asset_module.id],
                    purchase_value - value_amount_depreciation, context=context)
        for account_asset_asset in asset_module.account_asset_asset_ids:
            if account_asset_asset.state in ('open','idler','draft') :
                is_close = False
        if is_close:
            # self.write(cr, uid, ids, {'state':'open','low_amount':0,'date_low':date_low}, context)
            self.write(cr, uid, ids, {'state':'close','date_low':date_low}, context)
            for account_asset_asset in asset_module.account_asset_asset_ids:
                depreciation_line = depreciation_lin_obj.search(cr, uid, [('move_id', '=', False),('asset_id', '=' , account_asset_asset.id)])
                if depreciation_line:
                    depreciation_lin_obj.unlink(cr, uid, depreciation_line, context=context)
            depreciation_line = depreciation_lin_obj.search(cr, uid, [('move_id', '=', False), ('asset_module_id', '=' , asset_module.id)])
            if depreciation_line:
                depreciation_lin_obj.unlink(cr, uid, depreciation_line, context=context)
        return True


    def method_end(self, cr, uid, asset_module, depreciation_date, depreciation_tax, purchase_value,
                   value_amount_depreciation=None, context=None):

        #asset = self.browse(cr,uid,ids,context)
        amount = self._compute_board_amount_sum_asset(cr, uid, asset_module,depreciation_date, context=context)
        amount_precision = dp.get_precision('Account')(cr)[1]
        #amount = 0.0
        #value = float(purchase_value) * depreciation_tax / 100
        #amount = round(value / 12,amount_precision)
        if value_amount_depreciation:
                purchase_value = purchase_value - value_amount_depreciation
        cant_lines = purchase_value / amount
        if cant_lines % 1 < 0.5 and cant_lines % 1 > 0:
            cant_lines = int(round(cant_lines)) + 1
        else:
            cant_lines = int(round(cant_lines))
        initial_date = datetime.strptime(depreciation_date, '%Y-%m-%d')
        #str_cant_lines= str(cant_lines)
        #str_cant_lines = format(cant_lines, '.0f')
        last_date = initial_date + relativedelta(months=int(cant_lines) - 1)
        end_date = last_date.strftime('%Y-%m-%d')

        return end_date

    def onchange_method_end(self, cr, uid, ids, depreciation_date, depreciation_tax, purchase_value,
                            value_amount_depreciation=None, context=None):
        mount_precision = dp.get_precision('Account')(cr)[1]
        if not isinstance(value_amount_depreciation, (int, long, float)):
            context = value_amount_depreciation
            value_amount_depreciation = None
        if value_amount_depreciation <= 0:
            value_amount_depreciation = None
        res = {'value': {}}
        date = datetime.now()
        if depreciation_date:
            depreciation_date_date = datetime.strptime(depreciation_date, '%Y-%m-%d')
            if depreciation_date_date.month - date.month != 1:
                #warning = {'title': _('Warning!'),
                #           'message': _('The depreciation start date can be month after than the current date.')
                #}
                warning = {'title': _('Warning!'),
                           'message': _('The start date of the module depreciation should begin in the next month to the current date.')
                }

                return {'value': {'depreciation_date': False}, 'warning': warning}
        if depreciation_tax:
            depreciation_tax_domain = []
            depreciation_tax_old = 0
            for asset_module in self.browse(cr, uid, ids, context):
                for asset in asset_module.account_asset_asset_ids:
                    depreciation_tax_domain.append(asset.depreciation_tax)
                depreciation_tax_old = asset_module.depreciation_tax
            if depreciation_tax not in depreciation_tax_domain:
                warning = {'title': _('Warning!'),
                           'message': _('The depreciation tax should be that of an asset that belongs to the module.')
                }

                return {'value': {'depreciation_tax': depreciation_tax_old}, 'warning': warning}
        if depreciation_date and depreciation_tax and purchase_value:
            amount = 0.0
            value = float(purchase_value) * depreciation_tax / 100
            amount = round(value / 12,mount_precision)
            if value_amount_depreciation:
                purchase_value = purchase_value - value_amount_depreciation
            cant_lines = purchase_value / amount
            if cant_lines % 1 < 0.5 and cant_lines % 1 > 0:
                cant_lines = int(round(cant_lines)) + 1
            else:
                cant_lines = int(round(cant_lines))
            initial_date = datetime.strptime(depreciation_date, '%Y-%m-%d')
            last_date = initial_date + relativedelta(months=int(cant_lines - 1))
            end_date = last_date.strftime('%Y-%m-%d')
            res['value'] = {
                'method_end': end_date,
            }
        return res

    def move_idler(self, cr, uid, ids, context=None):
        return self.write(cr, uid, ids, {'state': 'idler'}, context=context)

    def move_draft(self, cr, uid, ids, context=None):
        return self.write(cr, uid, ids, {'state': 'draft'}, context=context)

    def move_close(self, cr, uid, ids, context=None):
        return self.write(cr, uid, ids, {'state': 'close'}, context=context)

    def create(self, cr, uid, vals, context=None):
        asset_category_obj = self.pool.get('account.asset.category')
        if vals.get('category_id', False):
            category_obj = asset_category_obj.browse(cr, uid, vals['category_id'], context=context)
            if category_obj:
                if vals.get('method_end', False):
                    if category_obj.method_end < vals['method_end']:
                        asset_category_obj.write(cr, uid, category_obj.id, {'method_end': vals['method_end']})
        asset_id = super(df_asset_module, self).create(cr, uid, vals, context=context)
        #if vals.get('code',False):
        #    self.compute_depreciation_board(cr, uid, [asset_id], context=context)
        return asset_id

    def write(self, cr, uid, ids, vals, context=None):
        account_asset_asset_obj = self.pool.get('account.asset.asset')
        if isinstance(ids, (int, long)):
            asset_module_data = self.browse(cr, uid, [ids], context=context)
        else:
            asset_module_data = self.browse(cr, uid, ids, context=context)

        asset_asset_asset_obj = self.pool.get('account.asset.asset')
        asset_category_obj = self.pool.get('account.asset.category')
        category_obj = False
        if vals.get('category_id', False):
            category_obj = asset_category_obj.browse(cr, uid, vals.get('category_id', False), context=context)
        elif asset_module_data[0].category_id:
            category_obj = asset_category_obj.browse(cr, uid, asset_module_data[0].category_id.id, context=context)

        #Por si un modulo no tiene la fecha de fin de depreciacion calcularsela
        # si cambia la tasa y la fecha de depreciacion cambiarla en todos los activos del modulo
        if not vals.get('method_end', False) and not asset_module_data[0].method_end:
            depreciation_date = asset_module_data[0].depreciation_date
            if vals.get('depreciation_date', False):
                depreciation_date = vals.get('depreciation_date', False)

            depreciation_tax = asset_module_data[0].depreciation_tax
            if vals.get('depreciation_tax', False):
                depreciation_tax = vals.get('depreciation_tax', False)

            purchase_value = asset_module_data[0].purchase_value
            if vals.get('purchase_value', False):
                purchase_value = vals.get('purchase_value', False)
            value_amount_depreciation = asset_module_data[0].value_amount_depreciation
            if vals.get('value_amount_depreciation', False):
                value_amount_depreciation = vals.get('value_amount_depreciation', False)
            if depreciation_date and depreciation_tax and purchase_value != 0.0:
                vals['method_end'] = self.method_end(cr, uid, asset_module_data[0], depreciation_date, depreciation_tax,
                                                     purchase_value, value_amount_depreciation, context)

        if vals.get('state', False) and vals['state'] == 'open':
            bigger_permanence = False
            for account_asset_asset in asset_module_data[0].account_asset_asset_ids:
                if account_asset_asset.bigger_permanence:
                    bigger_permanence = True
            if not bigger_permanence and asset_module_data[0] == 'draft':
                    raise osv.except_osv(_('Warning !'), _('You must select the longest asset.'))
            for account_asset_asset in asset_module_data[0].account_asset_asset_ids:
                account_asset_asset_obj.write(cr, uid, account_asset_asset.id, {'depreciation_tax': asset_module_data[0].depreciation_tax,
                                                                             'depreciation_date': asset_module_data[0].depreciation_date})
            vals['method_end'] = self.method_end(cr, uid, asset_module_data[0], asset_module_data[0].depreciation_date,
                                                 asset_module_data[0].depreciation_tax,
                                                 asset_module_data[0].purchase_value,
                                                 asset_module_data[0].value_amount_depreciation, context)
            #if asset_module_data[0].value_residual != asset_module_data[0].purchase_value:
            #    self.compute_depreciation_board(cr, uid, ids, asset_module_data[0].value_residual, context=context)
            #else:
            #    self.compute_depreciation_board(cr, uid, ids, context=context)


        if vals.get('method_end', False):
            if category_obj and category_obj.method_end < vals['method_end']:
                    asset_category_obj.write(cr, uid, category_obj.id, {'method_end': vals['method_end']})
        if vals.get('state', False):
            if vals['state'] == 'close':
                vals['close_date'] = time.strftime('%Y-%m-%d')

        # if asset_module_data[0].state == 'draft':
        #     if asset_module_data[0].account_asset_asset_ids and asset_module_data[0].account_asset_asset_ids[0].state == 'open':
        #         vals['state'] = 'open'

        asset_id_update = super(df_asset_module, self).write(cr, uid, ids, vals, context=context)
        if vals.get('inventory_number', False) and vals.get('inventory_number', False)!=asset_module_data[0].inventory_number:
            for account_asset_asset in asset_module_data[0].account_asset_asset_ids:
                account_asset_asset_obj.write(cr,uid,account_asset_asset.id,{'inventory_number':vals.get('inventory_number', False)}, context)
        if vals.get('code', False) and vals.get('code', False)!=asset_module_data[0].code:
            for account_asset_asset in asset_module_data[0].account_asset_asset_ids:
                account_asset_asset_obj.write(cr,uid,account_asset_asset.id,{'code':vals.get('code', False),'inventory_number':vals.get('inventory_number', False)}, context)
        if vals.get('area', False) and vals.get('area', False)!=asset_module_data[0].area:
            for account_asset_asset in asset_module_data[0].account_asset_asset_ids:
                account_asset_asset_obj.write(cr,uid,account_asset_asset.id,{'area':vals.get('area', False),'receiver_name':vals.get('receiver_name', False)}, context)
        #if vals.get('account_asset_asset_ids', False):
        #    if not context.get('is_link_asset_module', False):
        #        bigger_permanence = False
        #        account_asset_asset_ids = []
        #        for account_asset_asset_id in vals.get('account_asset_asset_ids', False):
        #            if account_asset_asset_id[2] and account_asset_asset_id[2].get('bigger_permanence',False):
        #                bigger_permanence = True
        #            elif not account_asset_asset_id[2]:
        #                account_asset_asset_ids.append(account_asset_asset_id[1])
        #        for account_asset_asset in self.pool.get('account.asset.asset').browse(cr, uid, account_asset_asset_ids, context=context):
        #            if account_asset_asset.bigger_permanence:
        #                bigger_permanence = True
        #        if not bigger_permanence:
        #            raise osv.except_osv(_('Warning !'), _('You must select the longest asset.'))
        #    else:
        #        context['is_link_asset_module'] = False
        #else:
        #    account_asset_asset_obj = self.pool.get('account.asset.asset')
        #    bigger_permanence = False
        #    if isinstance(ids,(int,long)):
        #        ids_1 = [ids]
        #    else:
        #        ids_1 = ids
        #    for account_asset_asset in asset_module_data[0].account_asset_asset_ids:
        #        if account_asset_asset.bigger_permanence:
        #            bigger_permanence = True
        #    if not bigger_permanence:
        #            raise osv.except_osv(_('Warning !'), _('You must select the longest asset.'))
        return asset_id_update

    def unlink(self, cr, uid, ids, context=None):
        for asset_module in self.browse(cr, uid, ids, context):
            if asset_module.state != 'draft':
                raise osv.except_osv(_('Error !'), _('Can not remove modules after confirmation of high.'))
            else:
                for account_asset_asset in asset_module.account_asset_asset_ids:
                    context['unlink_asset_module'] = True
                    if account_asset_asset.bigger_permanence:
                        self.pool.get('account.asset.asset').write(cr, uid, account_asset_asset.id, {'bigger_permanence': False,'asset_module_id':False}, context)
                    else:
                        self.pool.get('account.asset.asset').write(cr, uid, account_asset_asset.id, {'asset_module_id':False}, context)
        return super(df_asset_module, self).unlink(cr, uid, ids, context=context)

    _defaults = {
        'code': '',
        'method_time': 'end',
        'method_period': 1,
        'method': 'linear',
        'state': 'draft',
        'purchase_date': lambda obj, cr, uid, context: time.strftime('%Y-%m-%d'),
        'currency_id': lambda self, cr, uid, c: self.pool.get('res.users').browse(cr, uid, uid, c).company_id.currency_id.id,
        'company_id': lambda self, cr, uid, context: self.pool.get('res.company')._company_default_get(cr, uid, 'account.asset.asset',context=context),
        'receiver_name': _get_default_receiver_name,
        'area': _get_default_area,
        'is_initial_load': _get_default_initial_load,
        'category_id':_get_default_category_id,
        # 'low_amount': 1
    }


df_asset_module()


class account_asset_category(osv.osv):
    '''
    Solution of the Company 'Desoft' to extension the category the asset class through \
    the inheritance extension to the original class whit name account.asset.category \
    developed in 'OpenERP'.Are added important attributes to correctly configure the \
    categories of assets.

    The added fields:
    -- account_purchase_id: The field with name "Account of hight" \
         is the relation many2one with class account.account To specify \
         the account high required for the purchase of assets.
    -- account_dependencia_act_id: The field with name "Account operations among Dependencies asset" \
         is the relation many2one with class account.account To specify \
         the trading account between Dependencies-Active \
         required for movement of transfers sent.
    -- account_dependencia_pass_id: The field with name "Account operations among passive dependencies" \
         is the relation many2one with class account.account To specify \
         the trading account between Dependencies-Passive \
         required for movement of transfer received.
    -- account_inversiones_id: The field with name "Account state investments" \
         is the relation many2one with class account.account To specify \
         the state investment accounts required for movements: \
         low, transfer received, transfers sent,high by restructuring and Low for sale.
    -- account_ajust_falt_id: The field with name "Account Adjusts for lacking" \
         is the relation many2one with class account.account to specify the \
         adjustment for missing account required for movement of asset adjustment for missing.
    -- account_ajust_perd_id: The field with name "Account Adjusts for loss" \
         is the relation many2one with class account.account to specify the \
         loss adjustment account required for movement of asset loss adjustment.
    -- account_ajust_sobr_id: The field with name "Account Adjusts for surpluses" \
         is the relation many2one with class account.account to specify the \
         remaining adjustment account required for movement of asset adjustment for remaining.
    -- account_donationre_id: The field with name "Account Donations receive-exterior" \
         is the relation many2one with class account.account o specify the \
         account for donations received outer required for movement of asset \
         Donations received outer.
    -- account_donationee_id: The field with name "Account Donations give-exterior" \
         is the relation many2one with class account.account to specify the \
         donations account delivered outer required for movement of asset donations delivered outer .
    -- account_donationrn_id: The field with name "Account Donations receive-national" \
         is the relation many2one with class account.account to specify \
         the account of donations received national required for movement \
         of asset donations received national.
    -- account_donationen_id: The field with name "Account Donations give-national" \
         is the relation many2one with class account.account to specify the account \
         of donations delivered national required for movement of asset donations delivered national.
    -- account_transitory_id: The field with name "Transitory Account to link asset module" \
         is the relation many2one with class account.account to specify Transitory Account \
         for system operations required for the initial load of the assets and to link or\
         unlink an asset to a module through the movement: high to link or unlink a module \
         and low to link or unlink a module.
    -- account_valuation_more_id: The field with name "Account valuation More" \
         is the relation many2one with class account.account to specify the \
         revaluation account increasing value required for the movement of \
         valuation if this increases the value of the asset.
    -- account_valuation_less_id: The field with name "Account valuation Less" \
         is the relation many2one with class account.account to specify the \
         revaluation account diminishing value required for the movement of \
         valuation if this diminishes the value of the asset.
    -- depreciation_tax: The field with name "Depreciation tax" \
        is of type float required to determine the value of depreciation of assets.
    -- depreciation_tax: The field with name "Depreciation tax" \
        is of type float required to determine the value of depreciation of assets.
    '''
    _name = "account.asset.category"
    _description = "Asset category"
    _inherit = 'account.asset.category'

    def _get_default_journal(self, cr, uid, context=None):
        '''
        Define a default value to the field 'jornal_id'.
        @param cr: database cursor
        @param uid: current user id
        @type uid: integer
        @param context: (optional) context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        @type context: dictionary
        @return: journal id
        @type: integer
        '''
        journal = self.pool.get('account.journal').search(cr, uid, [('code', '=', 'ACAS')])
        return journal[0]

    _columns = {
        'code': fields.char('Code', size=6, required=True, help='Code of asset category'),
        'parent_id': fields.many2one('account.asset.category', 'Parent asset category',
                                     domain="[('internal_type', '=', 'view')]"),
        'child_ids': fields.one2many('account.asset.category', 'parent_id', 'Children assets category'),
        'account_purchase_id': fields.many2one('account.account', 'Account of hight',
                                               domain="[('type', 'not in', ('view','receivable','payable','liquidity','result')),('company_id', '=',company_id)]"),
        'account_dependencia_pass_id': fields.many2one('account.account',
                                                       'Account operations among passive dependencies',
                                                       domain="[('type', 'not in', ('view','receivable','payable','liquidity','result')),('company_id', '=',company_id)]"),
        'account_dependencia_act_id': fields.many2one('account.account', 'Account operations among Dependencies asset',
                                                      domain="[('type', 'not in', ('view','receivable','payable','liquidity','result')),('company_id', '=',company_id)]"),
        'account_inversiones_id': fields.many2one('account.account', 'Account state investments',
                                                  domain="[('type', 'not in', ('view','receivable','payable','liquidity','result')),('company_id', '=',company_id)]"),
        'account_ajust_falt_id': fields.many2one('account.account', 'Account Adjusts for lacking',
                                                 domain="[('type', 'not in', ('view','receivable','payable','liquidity','result')),('company_id', '=',company_id)]"),
        'account_ajust_perd_id': fields.many2one('account.account', 'Account Adjusts for loss',
                                                 domain="[('type', 'not in', ('view','receivable','payable','liquidity','result')),('company_id', '=',company_id)]"),
        'account_ajust_sobr_id': fields.many2one('account.account', 'Account Adjusts for surpluses',
                                                 domain="[('type', 'not in', ('view','receivable','payable','liquidity','result')),('company_id', '=',company_id)]"),
        'account_donationre_id': fields.many2one('account.account', 'Account Donations receive-exterior',
                                                 domain="[('type', 'not in', ('view','receivable','payable','liquidity','result')),('company_id', '=',company_id)]"),
        'account_donationee_id': fields.many2one('account.account', 'Account Donations give-exterior',
                                                 domain="[('type', 'not in', ('view','receivable','payable','liquidity','result')),('company_id', '=',company_id)]"),
        'account_donationrn_id': fields.many2one('account.account', 'Account Donations receive-national',
                                                 domain="[('type', 'not in', ('view','receivable','payable','liquidity','result')),('company_id', '=',company_id)]"),
        'account_donationen_id': fields.many2one('account.account', 'Account Donations give-national',
                                                 domain="[('type', 'not in', ('view','receivable','payable','liquidity','result')),('company_id', '=',company_id)]"),
        'account_transitory_id': fields.many2one('account.account', 'Transitory Account to link asset module',
                                                 domain="[('type', 'not in', ('view','receivable','payable','liquidity','result')),('company_id', '=',company_id)]"),
        'account_valuation_id': fields.many2one('account.account', 'Account valuation',
                                                 domain="[('type', 'not in', ('view','receivable','payable','liquidity','result')),('company_id', '=',company_id)]"),
        'account_valuation_more_id': fields.many2one('account.account', 'Account valuation More',
                                                domain="[('type', 'not in', ('view','receivable','payable','liquidity','result')),('company_id', '=',company_id)]"),
        'account_valuation_less_id': fields.many2one('account.account', 'Account valuation Less',
            domain="[('type', 'not in', ('view','receivable','payable','liquidity','result')),('company_id', '=',company_id)]"),
        'method_time': fields.selection([('end', 'Ending Date')], 'Time Method',
                                        help="Method used to obtain the date of depreciation."),
        'name': fields.char('Name', size=64, required=True, select=1, translate=True, help='Category name'),
        'depreciation_tax': fields.float('Depreciation tax'),
        'note': fields.text('Note'),
        'account_analytic_id': fields.many2one('account.analytic.account', 'Analytic account',
                                               domain="[('type', '!=', 'view')]"),
        'account_asset_id': fields.many2one('account.account', 'Asset account',
                                            domain="[('type', 'not in', ('view','receivable','payable','liquidity','result')),('company_id', '=',company_id)]"),
        'account_depreciation_id': fields.many2one('account.account', 'Depreciation account',
                                                   domain="[('type', 'not in', ('view','receivable','payable','liquidity','result')),('company_id', '=',company_id)]"),
        'account_expense_depreciation_id': fields.many2one('account.account', 'Depreciation expense account',
                                                           domain="[('type', 'not in', ('view','receivable','payable','liquidity','result')),('company_id', '=',company_id)]"),
        'company_id': fields.many2one('res.company', 'Company', required=False),
        'method': fields.selection([('linear', 'Linear'),('degressive','Degressive')], 'Computation Method',
                                   help="Method used to calculate the amount of the depreciation."),
        'method_number': fields.integer('Number of depreciation'),
        'method_period': fields.integer('Period length', help="Represents the estimated time in months between the depreciation of a period."),
        'method_progress_factor': fields.float('Degressive factor'),
        'method_end': fields.date('Ending date'),
        'journal_id': fields.many2one('account.journal', 'Journal'),
        'internal_type': fields.selection([
                                              ('view', 'View'),
                                              ('normal', 'Normal'),
                                          ], 'Internal Type',
                                          help="The 'Internal Type' is used for features available on " \
                                               "different types of accounts: view can not have journal items, consolidation are accounts that " \
                                               "can have children accounts for multi-company consolidations, payable/receivable are for " \
                                               "partners accounts (for debit/credit computations), closed for depreciated accounts."),
        'groups': fields.selection([('01', 'Building and construction'),
                                    ('02', 'Machine, equipment and transport'),
                                    ('03', 'Furniture and other objects'),
                                    ('04', 'Animals for work and productive use'),
                                    ('05', 'Permanent plantations'),
                                    ('06', 'Others')
                                   ], 'Groups'),
        'register_module':fields.boolean('Modules may include'),
        'indicator_id': fields.many2one('df.indicator', \
                                        'Indicator',
                                        help='Indicator that was affected for depreciation operation in the asset', \
                                        domain="[('type','=','normal')]"),
        'asset_ids': fields.one2many('account.asset.asset', 'category_id', 'Asset List'),
    }

    def _check_code(self, cr, uid, ids, context=None):
        '''
        Verify that the code of the asset category is not repeated.
        @param cr: database cursor
        @param uid: current user id
        @type uid: integer
        @param ids:  object id or list of object ids,
        @param context: (optional) context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        @type context: dictionary
        @return: True or False
        '''
        asset_category = self.pool.get('account.asset.category')
        category_obj = self.browse(cr, uid, ids[0], context)
        asset_category_id = asset_category.search(cr, uid, [('code', '=', category_obj.code),
                                                            ('company_id', '=', category_obj.company_id.id)])
        if not asset_category_id:
            return True
        if asset_category_id[0] != category_obj.id:
            return False
        return True

    def _check_category(self, cr, uid, ids, context=None):
        '''
        Check if the category has registered assets may not be of type 'view'.
        @param cr: database cursor
        @param uid: current user id
        @type uid: integer
        @param ids:  object id or list of object ids,
        @param context: (optional) context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        @type context: dictionary
        @return: True or False
        '''
        asset_associated = self.pool.get('account.asset.asset')
        category_obj = self.browse(cr, uid, ids[0], context)
        asset_ids = asset_associated.search(cr, uid, [('category_id', '=', category_obj.id),('state','in',('open','idler'))])
        if category_obj.internal_type == 'view' and asset_ids:
            return False
        return True

    def _check_method_end(self, cr, uid, ids, context=None):
        '''
        Check that the end date of depreciation is not less than the current date.
        @param cr: database cursor
        @param uid: current user id
        @type uid: integer
        @param ids:  object id or list of object ids,
        @param context: (optional) context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        @type context: dictionary
        @return: True or False
        '''
        asset_category = self.pool.get('account.asset.category')
        category_obj = self.browse(cr, uid, ids[0], context)
        date = time.strftime('%Y-%m-%d')
        # if category_obj.method_end:
        #     method_end = datetime.strptime(category_obj.method_end, '%Y-%m-%d')
        #     date = datetime.now()
        if category_obj.internal_type == "normal":
            if category_obj.method_end:
                if date > category_obj.method_end:
                    return False
        return True

    def _check_depreciation_tax(self, cr, uid, ids, context=None):
        '''
        Check that the depreciation rate is not 0.
        @param cr: database cursor
        @param uid: current user id
        @type uid: integer
        @param ids:  object id or list of object ids,
        @param context: (optional) context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        @type context: dictionary
        @return: True or False
        '''
        asset_category_obj = self.browse(cr, uid, ids[0], context)
        if asset_category_obj.internal_type == "normal":
            if asset_category_obj.depreciation_tax == 0:
                return False
        return True

    def _check_depreciation_tax_other(self, cr, uid, ids, context=None):
        '''
        Check that the depreciation rate is not greater than 100 .
        @param cr: database cursor
        @param uid: current user id
        @type uid: integer
        @param ids:  object id or list of object ids,
        @param context: (optional) context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        @type context: dictionary
        @return: True or False
        '''
        asset_category_obj = self.browse(cr, uid, ids[0], context)
        if asset_category_obj.internal_type == "normal":
            if asset_category_obj.depreciation_tax > 100:
                return False
        return True

    _constraints = [
        (_check_code, "The code already exists!", ['code', 'company_id']),
        (_check_category, "The category have assets registered!", ['name']),
        (_check_method_end, "The end date can not be less than the current date!", ['method_end']),
        (_check_depreciation_tax, "The rate of depreciation can not be 0!", ['depreciation_tax']),
        (_check_depreciation_tax_other, "The rate of depreciation can not major than 100!", ['depreciation_tax'])
    ]
    _sql_constraints = [
        ('name_unique', 'unique(name)', 'The name already exists!'),
    ]

    def on_change_parent(self, cr, uid, ids, code, parent_id, context=None):
        '''
        Function that controls changes in the parent category.
        @param cr: the current row, from the database cursor
        @param uid: current user id
        @type uid: integer
        @param parent_id: the identifier of parent category
        @type parent_id: integer
        @param code: category code
        @type code: char
        @param context: (optional) context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        @type context: dictionary
        @return: Returns a dictionary containing the definition for fields related to the selected parent category.
        @type: dictionary
        '''
        val = {'code': ''}
        res = []
        if parent_id:
            asset_category_obj = self.pool.get('account.asset.category')
            rec = asset_category_obj.read(cr, uid, [parent_id])

            if rec:
                if code:
                    val['code'] = rec[0]['code'] + '-' + code
                else:
                    val['code'] = rec[0]['code']
                val['groups'] = rec[0]['groups']

        return {'value': val}

    def onchange_account_asset(self, cr, uid, ids, account_asset_id, context=None):
        '''
        No se utiliza
        '''
        res = {'value': {}}
        if account_asset_id:
            res['value'] = {'account_depreciation_id': False}
        return res

    def on_change_depreciation_tax(self, cr, uid, ids, depreciation_tax, context=None):
        '''
        Function that controls the change in the depreciation tax.
        @param cr: the current row, from the database cursor,
        @param uid: current user id
        @type uid: integer
        @param depreciation_tax: the depreciation tax,
        @type depreciation_tax: float
        @param context: (optional) context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        @type context: dictionary
        @return: Returns a dictionary containing the definition for the 'depreciation_tax' field.
        @type: dictionary
        @raise Warning: * If the rate of depreciation is greater or equal than 100
        '''
        res = {'value': {}}
        asset_obj = self.pool.get('account.asset.asset')
        if depreciation_tax >= 100:
            warning = {'title': _('Warning!'),
                       'message': _('The depreciation rate can not be greater than or equal to 100.')
            }
            return {'value': {'depreciation_tax': False}, 'warning': warning}
        if ids:
            asset_ids = asset_obj.search(cr, uid, [('category_id', '=', ids[0])])
            for asset in asset_obj.browse(cr, uid, asset_ids, context):
                asset_obj.write(cr, uid, asset.id, {'depreciation_tax': depreciation_tax})
                asset_obj.compute_depreciation_board(cr, uid, [asset.id], context=context)
        res['value']['depreciation_tax'] = depreciation_tax
        return res

    def onchange_group(self, cr, uid, ids, groups, parent_id, context=None):
        '''
        Function that controls changes in the groups.
        @param cr: the current row, from the database cursor
        @param uid: current user id
        @type uid: integer
        @param groups: the groups of the asset category
        @type groups: selection
        @param parent_id: the identifier of parent category
        @type parent_id: integer
        @param context: (optional) context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        @type context: dictionary
        @return: Returns a dictionary containing the definition for the 'groups' field.
        @type: dictionary
        '''
        res = {'value': {}}
        if parent_id:
            asset_category_obj = self.pool.get('account.asset.category')
            rec = asset_category_obj.read(cr, uid, [parent_id])
            if rec:
                res['value']['groups'] = rec[0]['groups']

        return res

    def create(self, cr, uid, vals, context=None):
        '''
        Create a new record.

        @param cr: database cursor
        @param uid: current user id
        @type uid: integer
        @param vals: field values for new record,
        @type vals: dictionary
        @param context: optional context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        @type context: dictionary
        @return: id of new record created
        '''
        if not vals['groups']:
            asset_category_obj = self.pool.get('account.asset.category')
            rec = asset_category_obj.read(cr, uid, [vals['parent_id']])
            if rec:
                vals['groups'] = rec[0]['groups']
        category_id = super(account_asset_category, self).create(cr, uid, vals, context=context)
        return category_id

    def unlink(self, cr, uid, ids, context=None):
        '''
        Delete records with given ids.
        @param cr: the current row, from the database cursor,
        @param uid: current user id
        @type uid: integer
        @param ids:  object id or list of object ids,
        @param context: (optional) context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        @type context: dictionary
        @return: Return to delete record.
        @raise Warning: * if there are assets with that category.
        '''
        for category_obj in self.browse(cr, uid, ids, context):
            if category_obj.asset_ids:
                raise osv.except_osv(_('Warning !'), _('You can not remove the assets category with asset assigned.'))

        return super(account_asset_category, self).unlink(cr, uid, ids, context=context)

    _defaults = {
        'method_time': 'end',
        'method_period': 1,
        'journal_id': _get_default_journal,
        'method_progress_factor': 0.3,
    }


account_asset_category()


class account_asset_asset(osv.osv):
    '''
    Solution of the Company 'Desoft' to extension the asset class through \
    the inheritance extension to the original class whit name account.asset.asset \
    developed in 'OpenERP'.Are added important attributes to correctly configure the assets.

    The important fields:
        -- initial_load_id: Is the relation many2one with class df.initial.load.asset to \
         identify the assets that are introduced into the system for initial load
        -- asset_module_id: Is the relation many2one with class df.asset.module to \
        identify whether the asset is part of a module.
        -- area: Is the relation many2one with class df.resp.area to identify \
        which area of responsibility the asset belongs.
        -- receiver_name : Is the relation many2one with class hr.employee to \
        identify the responsible asset inside the area of responsibility.
        -- inventory_number: Is a char field that allows to identify of the asset \
        with a unique code which is composed of the asset code and code of the \
        category to which the asset belongs.
        -- depreciation_tax: is a float field required to determine the asset \
        depreciation value which may be equal or not to the depreciation rate \
        of the asset category
        -- depreciation_date: Is a date field to specify the start date \
        depreciation of the asset
        -- asset_control_ids: Is the relation one2many with class df.asset.control \
        to save all the movements of assets that not accounted

    '''
    _name = "account.asset.asset"
    _description = "Asset Magnament"
    _inherit = 'account.asset.asset'


    def _check_prorata(self, cr, uid, ids, context=None):

        res = super(account_asset_asset, self)._check_prorata(cr, uid, ids, context=context)

        return res

    def _amount_residual(self, cr, uid, ids, name, args, context=None):
        '''
        Function to calculate the residual value of the asset.
        @param cr: database cursor
        @param uid: current user id
        @type uid: integer
        @param ids:  object id or list of object ids
        @param context: (optional) context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        @type context: dictionary
        @return: Returns a dictionary with the residual value of each asset.
        '''
        res = {}

        for asset in self.browse(cr, uid, ids, context):
            residual = asset.purchase_value
            for line in asset.depreciation_line_ids:
                if line.state == 'posted':
                    #if line.remaining_value <residual:
                    residual = line.remaining_value
            if asset.value_amount_depreciation > 0 and residual == asset.purchase_value:
                res[asset.id] = asset.purchase_value - asset.value_amount_depreciation
            else:
                res[asset.id] = residual

        return res

    def _compute_board_amount(self, cr, uid, asset, i, residual_amount, amount_to_depr, undone_dotation_number,
                              posted_depreciation_line_ids, total_days, depreciation_date, context=None):
        '''
        Redeploying the function '_compute_board_amount' to calculate the \
        amount of monthly depreciation of assets.
        @param cr: database cursor
        @param uid: current user id
        @type uid: integer
        @param asset: object
        @param i: the line of depreciation
        @type i: integer
        @param residual_amount: Residual value of the asset
        @type residual_amount: float
        @param amount_to_depr: Value to depreciate
        @type amount_to_depr: float
        @param undone_dotation_number: The total number of lines of depreciation
        @type undone_dotation_number: integer
        @param total_days: The number of days a year
        @type total_days: integer
        @param depreciation_date: start depreciation date
        @type depreciation_date: datetime
        @param context: (optional) context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        @type context: dictionary
        @return: Returns amount to depreciate.
        @type:float
        '''
        #by default amount = 0
        mount_precision = dp.get_precision('Account')(cr)[1]
        amount = 0
        if i == undone_dotation_number:
            amount = residual_amount
        else:
            if asset.method == 'linear':
                #amount = amount_to_depr / (undone_dotation_number - len(posted_depreciation_line_ids))
                amount = ((amount_to_depr * asset.depreciation_tax) / 100 ) / 12

                if asset.prorata:
                    amount = amount_to_depr / asset.method_number
                    days = total_days - float(depreciation_date.strftime('%j'))
                    if i == 1:
                        amount = (amount_to_depr / asset.method_number) / 12 #total_days * days
                    elif i == undone_dotation_number:
                        amount = (amount_to_depr / asset.method_number) / 12 #total_days * (total_days - days)
            elif asset.method == 'degressive':
                #amount = residual_amount * asset.method_progress_factor
                amount = residual_amount * asset.method_progress_factor/ 12
                if asset.prorata:
                    days = total_days - float(depreciation_date.strftime('%j'))
                    if i == 1:
                        amount = (residual_amount * asset.method_progress_factor) / total_days * days
                    elif i == undone_dotation_number:
                        amount = (residual_amount * asset.method_progress_factor) / total_days * (total_days - days)
        return round(amount, mount_precision)

    def _compute_board_undone_dotation_nb(self, cr, uid, asset, depreciation_date, total_days, context=None):
        '''
        Redeploying the function '_compute_board_undone_dotation_nb' \
        to calculate the number of lines of depreciation.
        @param cr: database cursor
        @param uid: current user id
        @type uid: integer
        @param ids:  object id or list of object ids
        @param asset: object
        @param depreciation_date: start depreciation date
        @type depreciation_date: datetime
        @param context: (optional) context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        @type context: dictionary
        @return: Return the number of lines
        @type:integer
        '''
        undone_dotation_number = asset.method_number
        if asset.method_time == 'end':
            end_date = datetime.strptime(asset.method_end, '%Y-%m-%d')
            undone_dotation_number = 0
            while depreciation_date <= end_date:
                depreciation_date = (
                datetime(depreciation_date.year, depreciation_date.month, depreciation_date.day) + relativedelta(
                    months=+asset.method_period))
                undone_dotation_number += 1
        if asset.prorata:
            undone_dotation_number += 1
        return undone_dotation_number

    def compute_depreciation_board(self, cr, uid, ids, new_value_residual=None, context=None):
        '''
        Redeploying the function 'compute_depreciation_board' \
        to create the lines of depreciation for assets
        @param cr: database cursor
        @param uid: current user id
        @type uid: integer
        @param ids:  object id or list of object ids
        @param new_value_residual: residual value of the asset
        @type new_value_residual: float
        @param context: (optional) context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        @type context: dictionary
        @return: Return True
        '''
        if context == None and type(new_value_residual) == dict:
            context = new_value_residual
            new_value_residual = None
        if self.browse(cr, uid, ids, context)[0].category_id:
            depreciation_lin_obj = self.pool.get('account.asset.depreciation.line')
            #print context
            for asset in self.browse(cr, uid, ids, context=context):
                if asset.value_residual == 0.0 or asset.purchase_value == asset.value_amount_depreciation:
                    continue
                posted_depreciation_line_ids = depreciation_lin_obj.search(cr, uid, [('asset_id', '=', asset.id),
                                                                                     ('move_id', '!=', False)])
                old_depreciation_line_ids = []
                _old_depreciation_line_ids = []
                _deprec_value = 0.0
                if context.get('valuation', False) == False:
                    old_depreciation_line_ids = depreciation_lin_obj.search(cr, uid, [('asset_id', '=', asset.id),
                                                                                      ('move_id', '=', False)])
                    if context.get('compute_depreciation', False) == 1:
                        _old_depreciation_line_ids = depreciation_lin_obj.search(cr, uid, [
                            ('depreciation_date', '<=', asset.depreciation_date), ('asset_id', '=', asset.id),
                            ('move_id', '=', False)])
                        _old_depreciation_line_ids_n = depreciation_lin_obj.search(cr, uid, [
                            ('depreciation_date', '=', asset.depreciation_date), ('asset_id', '=', asset.id),
                            ('move_id', '=', False)])

                    _dif_old = [elold for elold in old_depreciation_line_ids if elold not in _old_depreciation_line_ids]
                    old_depreciation_line_ids = _dif_old
                    if context.get('high_move', False) == True:
                        _deprec_value = context.get('deprec_acum', False)

                        #print _deprec_amount
                else:
                    old_depreciation_line_ids = depreciation_lin_obj.search(cr, uid, [
                        ('depreciation_date', '>=', asset.depreciation_date), ('asset_id', '=', asset.id),
                        ('move_id', '=', False)])
                    _old_depreciation_line_ids = depreciation_lin_obj.search(cr, uid, [
                        ('depreciation_date', '<', asset.depreciation_date), ('asset_id', '=', asset.id),
                        ('move_id', '=', False)])

                    _last_depreciation_line_ids = depreciation_lin_obj.search(cr, uid, [
                        ('depreciation_date', '<', asset.depreciation_date), ('asset_id', '=', asset.id),
                        ('move_id', '=', False)], order='depreciation_date desc', limit=1)

                    _deprec_amount = depreciation_lin_obj.read(cr, uid, _last_depreciation_line_ids,
                                                               ['depreciated_value'], context=context)
                    #print _deprec_amount

                    if _deprec_amount:
                        _deprec_value = _deprec_amount[0]['depreciated_value']

                if old_depreciation_line_ids:
                    depreciation_lin_obj.unlink(cr, uid, old_depreciation_line_ids, context=context)

                amount_to_depr = residual_amount = asset.value_residual
                if new_value_residual:
                    amount_to_depr = asset.purchase_value
                    residual_amount = new_value_residual
                else:
                    amount_to_depr = residual_amount = asset.purchase_value

                if asset.prorata:
                    depreciation_date = datetime.strptime(
                        self._get_last_depreciation_date(cr, uid, [asset.id], context)[asset.id], '%Y-%m-%d')
                else:
                    # depreciation_date = 1st January of purchase year
                    purchase_date = datetime.strptime(asset.purchase_date, '%Y-%m-%d')
                    depreciation_date = datetime(purchase_date.year, 1, 1)
                    if asset.depreciation_date:
                        dp_date = datetime.strptime(asset.depreciation_date, '%Y-%m-%d')
                        depreciation_date = datetime(dp_date.year, dp_date.month, 1)
                    else:
                        depreciation_date = datetime(purchase_date.year, purchase_date.month, 1)

                day = depreciation_date.day
                month = depreciation_date.month
                year = depreciation_date.year
                total_days = (year % 4) and 365 or 366
                day = depreciation_date.day

                undone_dotation_number = self._compute_board_undone_dotation_nb(cr, uid, asset, depreciation_date,
                                                                                total_days, context=context)
                deprec_inst = []
                if posted_depreciation_line_ids:
                    deprec_inst = depreciation_lin_obj.read(cr, uid, posted_depreciation_line_ids,
                                                            ['depreciation_date'], context=context)
                    if deprec_inst:
                        deprec_inst = [d['depreciation_date'] for d in deprec_inst]

                if _old_depreciation_line_ids:
                    _deprec_inst = depreciation_lin_obj.read(cr, uid, _old_depreciation_line_ids, ['depreciation_date'],
                                                             context=context)
                    if _deprec_inst:
                        _deprec_inst = [d['depreciation_date'] for d in _deprec_inst]
                        for _dp in _deprec_inst:
                            deprec_inst.append(_dp)

                #for x in range(len(posted_depreciation_line_ids), undone_dotation_number):
                index_save = 0
                for x in range(0, undone_dotation_number):
                    i = x + 1
                    amount = self._compute_board_amount(cr, uid, asset, i, residual_amount, amount_to_depr,
                                                        undone_dotation_number, posted_depreciation_line_ids,
                                                        total_days, depreciation_date, context=context)
                    residual_amount -= amount
                    if depreciation_date.strftime('%Y-%m-%d') not in deprec_inst:
                        depreciated_value = 0.0
                        if not index_save and _deprec_value:
                            depreciated_value = _deprec_value
                        else:
                            depreciated_value = (asset.purchase_value - asset.salvage_value) - (
                            residual_amount + amount)
                        index_save += 1
                        is_check = True
                        if asset.asset_module_id:
                            is_check = False
                        vals = {
                            'amount': amount,
                            'asset_id': asset.id,
                            'asset_or_module': asset.category_id.name + '/' + asset.name + '-' + asset.code,
                            'sequence': i,
                            'name': str(asset.id) + '/' + str(i),
                            'remaining_value': residual_amount,
                            'depreciated_value': depreciated_value,
                            'depreciation_date': depreciation_date.strftime('%Y-%m-%d'),
                            'company_id': asset.company_id.id or False,
                            'company_code': asset.company_id.code or False,
                            'inventory_number': asset.inventory_number,
                            'purchase_value': asset.purchase_value,
                            'close_date': asset.close_date,
                            'depreciation_tax': asset.depreciation_tax,
                            'category_id':asset.category_id.id,
                            'is_check':is_check
                        }
                        depreciation_lin_obj.create(cr, uid, vals, context=context)
                        # Considering Depr. Period as months
                    depreciation_date = (datetime(year, month, day) + relativedelta(months=+asset.method_period))
                    day = depreciation_date.day
                    month = depreciation_date.month
                    year = depreciation_date.year
        return True


    def _check_purchase_value(self, cr, uid, ids, context=None):
        '''
        This function validates that the value of the asset is greater than zero
        @param cr: database cursor
        @param uid: current user id
        @type uid: integer
        @param ids:  object id or list of object ids
        @param context: (optional) context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        @type context: dictionary
        @return: Return True or False.
        '''
        asset_obj = self.browse(cr, uid, ids[0], context)
        if asset_obj.purchase_value <= 0:
            return False
        return True

    def _check_depreciation_tax(self, cr, uid, ids, context=None):
        asset_obj = self.browse(cr, uid, ids[0], context)
        if asset_obj.depreciation_tax == 0:
            return False
        return True

    def _check_depreciation_tax_other(self, cr, uid, ids, context=None):
        asset_obj = self.browse(cr, uid, ids[0], context)
        if asset_obj.depreciation_tax > 100:
            return False
        return True

    def _check_code_asset(self, cr, uid, ids, context=None):
        '''
        This function validates the asset inventory number does not repeat
        @param cr: database cursor
        @param uid: current user id
        @type uid: integer
        @param ids:  object id or list of object ids
        @param context: (optional) context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        @type context: dictionary
        @return: Return True or False.
        '''
        asset_obj = self.browse(cr, uid, ids[0], context)
        asset_code = self.pool.get('account.asset.asset')
        asset_module_code = self.pool.get('df.asset.module')
        asset_id = asset_code.search(cr, uid,
                                     [('inventory_number', '=', asset_obj.inventory_number), ('company_id', '=', asset_obj.company_id.id), ('asset_module_id', '=', False)])
        asset_module_id = asset_module_code.search(cr, uid,
                                     [('inventory_number', '=', asset_obj.inventory_number), ('company_id', '=', asset_obj.company_id.id)])
        if not asset_obj.inventory_number:
            return True
        if asset_id and asset_id[0] != asset_obj.id:
            return False
        if not asset_obj.asset_module_id and asset_module_id:
            return False
        return True

    def _check_method_period(self, cr, uid, ids, context=None):
        asset_obj = self.browse(cr, uid, ids[0], context)
        if asset_obj.method_period <= 0:
            return False
        return True

    def _check_name_code_asset(self, cr, uid, ids, context=None):
        asset_obj_inst = self.browse(cr, uid, ids[0], context)
        asset_obj = self.pool.get('account.asset.asset')
        asset_id = asset_obj.search(cr, uid, [('code', '=', asset_obj_inst.code), ('name', '=', asset_obj_inst.name)])
        if asset_id[0] != asset_obj_inst.id:
            return False
        return True

    def _check_method_end_asset(self, cr, uid, ids, context=None):
        asset_obj = self.browse(cr, uid, ids[0], context)
        asset_code = self.pool.get('account.asset.asset')
        asset_id = asset_code.search(cr, uid, [('code', '=', asset_obj.code)])

        end_date = datetime.strptime(asset_obj.method_end, '%Y-%m-%d')
        depreciation_date = datetime.strptime(asset_obj.depreciation_date, '%Y-%m-%d')

        if depreciation_date >= end_date:
            return False
            # else:
        #     if depreciation_date.month >= end_date.month and depreciation_date.year >= end_date.year:
        #         return False
        return True

    def _check_method_end_asset1(self, cr, uid, ids, context=None):
        asset_obj = self.browse(cr, uid, ids[0], context)
        asset_code = self.pool.get('account.asset.asset')
        asset_id = asset_code.search(cr, uid, [('code', '=', asset_obj.code)])

        end_date = datetime.strptime(asset_obj.method_end, '%Y-%m-%d')
        depreciation_date = datetime.strptime(asset_obj.depreciation_date, '%Y-%m-%d')

        if depreciation_date.month == end_date.month and depreciation_date.year == end_date.year:
            return False
        return True

    def _check_depreciation_date_asset(self, cr, uid, ids, context=None):

        year = time.strftime('%Y')
        month = time.strftime('%m')
        date = time.strftime('%Y-%m-%d')
        asset_obj = self.browse(cr, uid, ids[0], context)
        if asset_obj.depreciation_date < date:
            return False
            # if datetime.strptime(asset_obj.depreciation_date, '%Y-%m-%d').year == int(year):
        #     if datetime.strptime(asset_obj.depreciation_date, '%Y-%m-%d').month < int(month):
        #         return False
        # elif datetime.strptime(asset_obj.depreciation_date, '%Y-%m-%d').year < int(year):
        #     return False
        return True

    def _check_asset_principal_data(self, cr, uid, ids, context=None):
        '''
        Function that validates some asset data before making any movement.
        @param cr: database cursor
        @param uid: current user id
        @type uid: integer
        @param ids:  object id or list of object ids
        @param context: (optional) context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        @type context: dictionary
        @return: Returns True.
        @raise Error: * If the asset has no category
        @raise Error: * If the asset depreciation rate is less than or equal to 0
        @raise Error: * If the asset depreciation rate is greater than 100
        @raise Error: * If the asset has no start date depreciation
        @raise Error: * If the asset does not have code
        '''
        for asset in self.browse(cr, uid, ids, context):
            if not asset.category_id:
                raise osv.except_osv(_('Error !'), _('The asset must belong to a category.'))
            if asset.depreciation_tax <= 0.0:
                raise osv.except_osv(_('Error !'), _('The rate of depreciation can not be 0!'))
            elif asset.depreciation_tax > 100.0:
                raise osv.except_osv(_('Error !'), _('The rate of depreciation can not major than 100!'))
            if not asset.depreciation_date:
                raise osv.except_osv(_('Error !'), _('The asset must have a start date for the beggining of depreciation.'))
            if not asset.code:
                raise osv.except_osv(_('Error !'), _('The asset must have a code.'))
        return True

    def deference_date(self, cr, uid, date_start, date_stop, context=None):
        time_delta = date_stop - date_start
        days = time_delta.days + float(time_delta.seconds) / 86400
        return days

    def _depreciation_rate(self, cr, uid, ids, name, args, context=None):
        '''
        Function that calculates what percentage represents the \
        current day inside the time range that each asset has to depreciate.
        @param cr: database cursor
        @param uid: current user id
        @type uid: integer
        @param ids:  object id or list of object ids
        @param context: (optional) context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        @type context: dictionary
        @return: Returns a dictionary with the range of depreciation for each asset .
        '''
        res = {}
        today = datetime.now()
        total_day = calendar.monthrange(today.year, today.month)
        tot = today.day * 100.0 / total_day[1]
        depreciation_date = datetime(today.year, today.month, 1)
        for asset in self.browse(cr, uid, ids, context=context):
            is_depreciation = False
            for depreciation in asset.depreciation_line_ids:
                if datetime.strptime(depreciation.depreciation_date,
                                     '%Y-%m-%d') == depreciation_date and depreciation.state == 'draft':
                    is_depreciation = True
            if is_depreciation and asset.state in ('open', 'idler') and not asset.asset_module_id:
                res[asset.id] = tot
            else:
                res[asset.id] = 0.0
        return res


    def fields_get(self, cr, uid, allfields=None, context=None, write_access=True):
        res = super(account_asset_asset, self).fields_get(cr, uid, allfields, context, write_access)
        # add reified groups fields
        for app, kind, gs in self.pool.get('res.groups').get_groups_by_application(cr, uid, context):
            if kind == 'selection':
                r = kind
                ## selection group field
                #cad = _('Displays the list of roles that can be assigned:')
                #tips = ['%s %s' % (g.name, g.comment or '') for g in gs]
                #res[name_selection_groups(map(int, gs))] = {
                #    'type': 'selection',
                #    'string': app and app.name or _('Other'),
                #    'selection': [(False, '')] + [(g.id, g.name) for g in gs],
                #    'help': cad +'\n' + '\n'.join(tips),
                #}
        return res

    def fields_view_get(self, cr, user, view_id=None, view_type='form',
                        context=None, toolbar=False, submenu=False):
        res = super(account_asset_asset, self).fields_view_get(cr, user,
                                                               view_id, view_type,
                                                               context, toolbar=toolbar,
                                                               submenu=submenu)

        return res

    def _get_move_rented(self, cr, uid, ids, name, args, context=None):
        res = {}
        asset_move_obj = self.pool.get('df.asset.move')
        for line in self.browse(cr, uid, ids, context=context):
            res[line.id] = False
            asset_move_ids = asset_move_obj.search(cr, uid, [('account_asset_asset_id','=',line.id),
                                                             ('asset_move_category_code','=','21'),('predecessor_move_id','=',False)], context=context)
            if asset_move_ids:
                res[line.id] = True
        return res

    def _get_move_repair(self, cr, uid, ids, name, args, context=None):
        res = {}
        asset_move_obj = self.pool.get('df.asset.move')
        for line in self.browse(cr, uid, ids, context=context):
            res[line.id] = False
            asset_move_ids = asset_move_obj.search(cr, uid, [('account_asset_asset_id','=',line.id),
                                                             ('asset_move_category_code','=','22'),('predecessor_move_id','=',False)], context=context)
            #for move in asset_move_obj.browse(cr, uid, asset_move_ids, context=context):
                #if move.asset_move_category_code == '22':
            if asset_move_ids:
                res[line.id] = True
        return res

    _columns = {
        'asset_resource': fields.many2one('df.resource', "Resource",
                                          states={'open': [('readonly', False)], 'idler': [('readonly', True)]}),
        'name': fields.char('Name', size=64, required=True, readonly=True,
                            states={'draft': [('readonly', False)], 'idler': [('readonly', True)]},
                            help='Name of asset'),
        'code': fields.char('Code', size=10, required=False,
                            states={'open': [('readonly', False)], 'idler': [('readonly', True)]},
                            help='Number of asset'),
        'inventory_number': fields.char("Number of inventory", size=20, readonly=True,
                                        states={'open': [('readonly', False)], 'idler': [('readonly', True)]}),
        #'area': fields.many2one('df.resp.area', 'Area of responsibility',readonly=True, states={'open':[('readonly',False)], 'idler':[('readonly',True)]}),
        'area': fields.many2one('df.resp.area', 'Area of responsibility'),
        'receiver_name': fields.many2one('hr.employee', 'Receptor name',
                                         states={'open': [('readonly', False)], 'idler': [('readonly', True)]}),
        'exploitation_date': fields.date("Date of exploitation",
                                         states={'open': [('readonly', False)], 'idler': [('readonly', True)]}),
        'depreciation_tax': fields.float('Depreciation tax', states={'open': [('readonly', False)]},
                                         digits_compute=dp.get_precision('Account')),
        'method_time': fields.selection([('end', 'Ending date')], 'Time Method', required=False, readonly=True,
                                        states={'draft': [('readonly', False)], 'idler': [('readonly', True)]},
                                        help="Method used to obtain the date of depreciation."),
        'time_life': fields.integer("Time of life"),
        'category_id': fields.many2one('account.asset.category', 'Asset category',
                                       required=False, change_default=True, readonly=True,
                                       states={'draft': [('readonly', False)], 'idler': [('readonly', True)]},
                                       domain="[('internal_type', '!=', 'view')]",
                                       help='Represent the category to belong the asset'),
        'asset_category_code': fields.char("Category code", size=20),
        'purchase_value': fields.float('Gross value ', required=True, readonly=True,
                                       states={'draft': [('readonly', False)], 'idler': [('readonly', True)]},
                                       help='Represents the acquisition value of the asset, which is composed by the purchase price plus transportation costs to the entity. The gross value of the asset should be a representative amount because it can not be considered as an asset.',
                                       digits_compute=dp.get_precision('Account')),
        'asset_module_id': fields.many2one('df.asset.module', 'Asset module'),
        'account_move_line_ids': fields.one2many('account.move.line', 'asset_id', 'Entries', readonly=True,
                                                 states={'draft': [('readonly', False)],
                                                         'idler': [('readonly', True)]}),
        'currency_id': fields.many2one('res.currency', 'Currency', required=True, readonly=True,
                                       states={'draft': [('readonly', False)], 'idler': [('readonly', True)]}),
        'company_id': fields.many2one('res.company', 'Company', required=True, readonly=True,
                                      states={'draft': [('readonly', False)], 'idler': [('readonly', True)]},
                                      help='Company to which belongs the asset'),
        'note': fields.text('Note'),
        'parent_id': fields.many2one('account.asset.asset', 'Parent asset', readonly=True,
                                     states={'draft': [('readonly', False)], 'idler': [('readonly', True)]}),
        'child_ids': fields.one2many('account.asset.asset', 'parent_id', 'Children assets'),
        'purchase_date': fields.date('Purchase Date', required=True, readonly=True,
                                     states={'draft': [('readonly', False)], 'idler': [('readonly', True)]},
                                     help='Purchase date of the asset'),
        'close_date': fields.date('Close Date'),
        'state': fields.selection([('draft', 'Draft'), ('open', 'In use'), ('idler', 'Idler'), ('close', 'Close')],
                                  'State', required=True,
                                  help="When an asset is created, the state is 'Draft'.\n" \
                                       "If the asset is confirmed, the state goes in 'In use' and the depreciation lines can be posted in the accounting.\n" \
                                       "You can manually close an asset when the depreciation is over. If the last line of depreciation is posted, the asset automatically goes in that state."),
        'active': fields.boolean('Active'),
        'depreciation_rate': fields.function(_depreciation_rate, method=True, string='Time range for depreciation',
                                             type='float'),
        'partner_id': fields.many2one('res.partner', 'Partner', readonly=True,
                                      states={'draft': [('readonly', False)], 'idler': [('readonly', True)]}),
        'method': fields.selection([('linear', 'Linear'),('degressive','Degressive')], 'Computation Method', required=False,
                                   states={'draft': [('readonly', False)], 'idler': [('readonly', True)]},
                                   help="Method used to calculate the amount of the depreciation."),
        'method_number': fields.integer('Number of depreciation', readonly=True,
                                        states={'draft': [('readonly', False)], 'idler': [('readonly', True)]},
                                        help="Calculates Depreciation within specified interval"),
        'method_period': fields.integer('Period length', required=False, readonly=True,
                                        states={'draft': [('readonly', False)], 'idler': [('readonly', True)]},
                                        help="Represents the estimated time in months between the depreciation of a period.."),
        'method_end': fields.date('Ending date', readonly=True, ),
        'method_progress_factor': fields.float('Degressive factor', readonly=True,
                                               states={'draft': [('readonly', False)], 'idler': [('readonly', True)]}),
        'value_residual': fields.function(_amount_residual, method=True, digits_compute=dp.get_precision('Account'),
                                          string='Residual Value'),
        'value_amount_depreciation': fields.float('Amount Depreciation', readonly=True,
                                                  states={'draft': [('readonly', False)]}),
        'prorata': fields.boolean('Prorata Temporis', readonly=True, states={'draft': [('readonly', False)]},
                                  help='Indicates that the first depreciation entry for this asset have to be done from the purchase date instead of the first January'),
        'history_ids': fields.one2many('account.asset.history', 'asset_id', 'History', readonly=True),

        'depreciation_line_ids': fields.one2many('account.asset.depreciation.line', 'asset_id', 'Depreciation Lines',
                                                 readonly=True, states={'draft': [('readonly', False)],
                                                                        'open': [('readonly', False)]}),
        'salvage_value': fields.float('Salvage value', digits_compute=dp.get_precision('Account'),
                                      help="It is the amount you plan to have that you cannot depreciate.",
                                      readonly=True,
                                      states={'draft': [('readonly', False)], 'idler': [('readonly', True)]}),
        'depreciation_date': fields.date("Depreciation date", required=False,
                                         states={'open': [('readonly', False)], 'idler': [('readonly', True)]},
                                         help='Date in that begins to depreciate the asset. The start date of depreciation must be in the following month to the current date.'),
        'space_area': fields.char('Space', help='Space for amplifications and modernizations',
                                  size=20, translate=True),
        'transport_country': fields.many2one('res.country', 'Country'),
        'transport_model': fields.char('Model', size=20),
        'equipment_type': fields.many2one('df.asset.machinery.type', 'Machinery type'),
        'transport_mark': fields.char('Mark', size=20),
        'transport_serial_number': fields.char('Serial number', size=20),
        'transport_tonnage': fields.float('Tonnage'),
        'transport_chassis_number': fields.char('Chassis number', size=20),
        'transport_manufacture_date': fields.date('Manufacture Date', size=20),
        'transport_number_motor': fields.char('Number Motor', size=20),
        'transport_fuel_type': fields.char('Fuel Type', size=20),
        'transport_power': fields.float('Power'),
        'transport_chapa': fields.char('Plates', size=20),
        'transport_space_add': fields.char('Space', size=20,
                                           help='Space for the biggest attaches and their possible substitutions'),
        'furniture_country': fields.many2one('res.country', 'Country'),
        'furniture_model': fields.char('Model', size=20),
        'furniture_type': fields.many2one('df.asset.furniture.type', 'Type of furniture'),
        'furniture_mark': fields.char('Mark', size=20),
        'furniture_serial_number': fields.char('Serial Number', size=20),
        'rel_space': fields.char('Space', help='Space to relate the corresponding assets', size=20),
        'animals_purpose': fields.char('Purpose', size=20),
        'identification_number': fields.char('Identification Number', size=20),
        'asset_control_ids': fields.one2many('df.asset.control', 'asset_id', 'Asset Control List'),
        'tec_state': fields.many2one('df.technical.state', 'State technical asset'),
        'old_tec_state': fields.integer('technical state'),
        'old_depreciation_date': fields.date('depreciation date'),
        'old_area': fields.integer('area'),
        'old_receiver_name': fields.integer('receiver_name'),
        'old_company_id': fields.integer('company'),
        'old_purchase_date': fields.date('purchase date'),
        'bigger_permanence':fields.boolean('Bigger Permanence'),
        'old_purchase_value': fields.float('purchase value', digits_compute=dp.get_precision('Account')),
        'initial_load_id': fields.many2one('df.initial.load.asset', 'Initial Load'),
        'asset_module_link_id': fields.many2one('df.asset.module.link', 'Link Assets to a Module'),
        'is_module': fields.boolean('Is Module'),
        'origin_asset_link_module': fields.integer('Assets that originated in a module entailment'),
        #'asset_monthy_depreciation': fields.many2one('df.monthly.depreciation.entries', 'Asset Depreciation Monthly'),
        'asset_general_report': fields.one2many('df_asset.general.reports', 'asset_report', 'Depreciation Mensual Report '),
        'rented_asset': fields.boolean('Alquilado',help="Indicates if the asset is rented."),
        'asset_repair': fields.boolean('En reparación',help="Indicates if the asset is in repair."),
        'is_asset_rented': fields.function(_get_move_rented, type='boolean', method=True, store=False),
        'is_asset_repair': fields.function(_get_move_repair, type='boolean', method=True, store=False),

    }

    _constraints = [
        (_check_purchase_value, "The gross value must be greater than 0!", ['purchase_value']),
        (_check_code_asset, "The inventory number already exists in the company!", ['code', 'company_id']),
    ]

    def name_get(self, cr, uid, ids, context=None):
        '''
        Redefines a new name for the assets.
        @param cr: database cursor
        @param uid: current user id
        @type uid: integer
        @param ids:  object id or list of object ids
        @param context: (optional) context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        @type context: dictionary
        @return: return a list with the new name.
        @type:list
        '''
        if context is None:
            context = {}
        if not ids:
            return []
            #reads = self.read(cr, uid, ids, ['name', 'code', 'category_id'], context=context)
        reads = self.browse(cr, uid, ids, context=context)
        res = []
        for record in reads:
            name = record.name
            code = record.code
            if record.category_id:
                name = record.category_id.name + ' / ' + name
                if code:
                    name = name + ' - ' + code
            res.append((record.id, name))
        return res

    def onchange_category_id(self, cr, uid, ids, category_id, code, asset_module_id, context=None):
        '''
        This function onchange_category_id: Function that controls the change in the asset category
        @param cr: database cursor
        @param uid: current user id
        @type uid: integer
        @param category_id: the identifier of the asset category entered by the user
        @type category_id: integer
        @param code: the asset code entered by the user
        @type code: char
        @param asset_module_id: the identifier of the module if the asset belongs to one
        @type asset_module_id: integer
        @param context: (optional) context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        @type context: dictionary
        @return: Returns a dictionary containing definitions for the fields relating to the depreciation of the asset.
        @raise Warning: * If the selected category does not allow register assets modules
        '''
        res = {'value': {}}
        if not code:
            code = ''
        asset_category_obj = self.pool.get('account.asset.category')
        if category_id:
            category_obj = asset_category_obj.browse(cr, uid, category_id, context=context)
            account_asset_assets = False
            if ids:
                account_asset_assets = False
                if not context.get('initial_load'):
                    account_asset_assets = self.browse(cr, uid, ids, context)
                    asset_module_id = account_asset_assets[0].asset_module_id
                if asset_module_id:
                    if category_obj.register_module:
                        res['value'] = {
                            'method': category_obj.method,
                            'method_number': category_obj.method_number,
                            'method_time': category_obj.method_time,
                            'method_period': category_obj.method_period,
                            'method_progress_factor': category_obj.method_progress_factor,
                            'method_end': category_obj.method_end,
                            'prorata': category_obj.prorata,
                            'asset_category_code': category_obj.groups,
                            #'purchase_value': False,
                            'depreciation_tax': category_obj.depreciation_tax
                            #'code': category_obj.code,
                            # 'model': category_obj.code,
                        }
                    else:
                        if not context.get('is_initial_load'):
                            category_id = account_asset_assets[0].category_id.id
                        else:
                            category_id = False
                        res['value'] = {
                            'category_id': category_id,
                        }
                        warning = {'title': _('Warning!'),
                               'message': _('Debe seleccionar una categoria que permita registrar modulos de activos.')}
                        res['warning']= warning
                else:
                    res['value'] = {
                        'method': category_obj.method,
                        'method_number': category_obj.method_number,
                        'method_time': category_obj.method_time,
                        'method_period': category_obj.method_period,
                        'method_progress_factor': category_obj.method_progress_factor,
                        'method_end': category_obj.method_end,
                        'prorata': category_obj.prorata,
                        'asset_category_code': category_obj.groups,
                        #'purchase_value': False,
                        'inventory_number': category_obj.code + '-' + code,
                        'depreciation_tax': category_obj.depreciation_tax
                        #'code': category_obj.code,
                        # 'model': category_obj.code,
                    }
            else:
                res['value'] = {
                    'method': category_obj.method,
                    'method_number': category_obj.method_number,
                    'method_time': category_obj.method_time,
                    'method_period': category_obj.method_period,
                    'method_progress_factor': category_obj.method_progress_factor,
                    'method_end': category_obj.method_end,
                    'prorata': category_obj.prorata,
                    'asset_category_code': category_obj.groups,
                    #'purchase_value': False,
                    'inventory_number': category_obj.code + '-' + code,
                    'depreciation_tax': category_obj.depreciation_tax
                    #'code': category_obj.code,
                    # 'model': category_obj.code,
                }
            if category_obj.register_module:
               res['value']['is_module'] = True
            else:
                res['value']['is_module'] = False
                res['value']['asset_module_id'] = False
        return res

    def onchange_method_end(self, cr, uid, ids, depreciation_date, depreciation_tax, purchase_value,
                            value_amount_depreciation=None, context=None):
        '''
        Function that controls changes in the value of assets as well as \
        the accumulated depreciation, the rate and the date of depreciation for \
        calculate the end date depreciation.
        @param cr: database cursor
        @param uid: current user id
        @type uid: integer
        @param depreciation_date: the depreciation date entered by the user
        @type depreciation_date: string
        @param depreciation_tax: the depreciation tax entered by the user
        @type depreciation_tax: int
        @param purchase_value: the asset value entered by the user
        @type purchase_value: int
        @param value_amount_depreciation: the accumulated depreciation entered by the user if the asset \
        comes for initial load,
        @type value_amount_depreciation: int
        @param context: (optional) context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        @type context: dictionary
        @return: Returns a dictionary that contains the end date depreciation.
        @raise Warning: If the rate of depreciation is greater than or equal to 100
        @raise Warning: If the start date of depreciation is not at least the next month to the current month
        @raise Warning: If the value of the asset is less than 1
        @raise Warning: If the value of the accumulated depreciation is less than the value of the asset
        '''
        date = datetime.now()
        if depreciation_tax:
            if depreciation_tax >= 100:
                warning = {'title': _('Warning!'),
                           'message': _('The depreciation rate should be less than 100%.')
                }
                return {'value': {'depreciation_tax': False}, 'warning': warning}
        if depreciation_date:
            # depreciation_date = (datetime.strptime(depreciation_date, '%Y-%m-%d') + relativedelta(months=1))
            depreciation_date_date = (datetime.strptime(depreciation_date, '%Y-%m-%d') - relativedelta(months=1))
            # date_1
            if not depreciation_date_date.month == date.month or not depreciation_date_date.year == date.year:
                #warning = {'title': _('Warning!'),
                #           'message': _('The depreciation start date can be month after than the current date.')
                #}
                warning = {'title': _('Warning!'),
                           'message': _('The start date of the asset depreciation should begin in the next month to the current date.')
                }
                return {'value': {'depreciation_date': False}, 'warning': warning}

        if purchase_value and purchase_value < 1:
            warning = {'title': _('Warning!'),
                       'message': _('The gross value of the asset should be a representative amount because it can not be considered as an asset.')
            }
            return {'value': {'purchase_value': False}, 'warning': warning}
        if not isinstance(value_amount_depreciation, (int, long, float)):
            context = value_amount_depreciation
            value_amount_depreciation = None
        elif value_amount_depreciation > purchase_value and purchase_value != 0.0:
            warning = {'title': _('Warning!'),
                           'message': _('The value of accumulated depreciation can not be greater than the gross value of the asset.')
                }

            return {'value': {'value_amount_depreciation': False}, 'warning': warning}
        elif value_amount_depreciation == purchase_value:
            return {'value': {'method_end': False}}
        res = {'value': {}}
        if depreciation_date and depreciation_tax and purchase_value:
            mount_precision = dp.get_precision('Account')(cr)[1]
            amount = 0.0
            value = float(purchase_value) * depreciation_tax / 100
            amount = round(value / 12,mount_precision)
            if value_amount_depreciation:
                purchase_value = purchase_value - value_amount_depreciation
            cant_lines = purchase_value / amount
            if cant_lines % 1 < 0.5 and cant_lines % 1 > 0:
                cant_lines = int(round(cant_lines)) + 1
            else:
                cant_lines = int(round(cant_lines))
            initial_date = datetime.strptime(depreciation_date, '%Y-%m-%d')
            last_date = initial_date + relativedelta(months=int(cant_lines - 1))
            end_date = last_date.strftime('%Y-%m-%d')
            res['value'] = {
                'method_end': end_date,
            }
        return res

    def method_end(self, cr, uid, depreciation_date, depreciation_tax, purchase_value, value_amount_depreciation=None, context=None):
        '''
        Function that calculates the end date of depreciation \
        through the date of depreciation, the value of the asset, \
        the depreciation rate and the accumulated depreciation.
        @param cr: database cursor
        @param uid: current user id
        @type uid: integer
        @param depreciation_date: the depreciation date
        @type depreciation_date: string
        @param depreciation_tax: the depreciation tax
        @type depreciation_tax: float
        @param purchase_value: the asset value
        @type purchase_value: float
        @param value_amount_depreciation: the accumulated depreciation entered by the \
        user if the asset comes for initial load,
        @type value_amount_depreciation: float
        @param context: (optional) context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        @type context: dictionary
        @return: Returns the end date depreciation.
        @type: string
        '''
        mount_precision = dp.get_precision('Account')(cr)[1]
        amount = 0.0
        value = float(purchase_value) * depreciation_tax / 100
        amount = round(value / 12,mount_precision)
        if value_amount_depreciation:
                purchase_value = purchase_value - value_amount_depreciation
        cant_lines = purchase_value / amount
        if cant_lines % 1 < 0.5 and cant_lines % 1 > 0:
            cant_lines = int(round(cant_lines)) + 1
        else:
            cant_lines = int(round(cant_lines))
        initial_date = datetime.strptime(depreciation_date, '%Y-%m-%d')
        #str_cant_lines= str(cant_lines)
        #str_cant_lines = format(cant_lines, '.0f')
        last_date = initial_date + relativedelta(months=int(cant_lines) - 1)
        end_date = last_date.strftime('%Y-%m-%d')

        return end_date

    def depreciation_date(self, cr, uid, purchase_date, context=None):
        date = datetime.strptime(purchase_date, '%d-%m-%Y')
        #     date = p_date + relativedelta(months=int(cant_lines-1))
        initial_date = date.strftime('%Y-%m-%d')
        return initial_date

    def onchange_code(self, cr, uid, ids, category_id, code, asset_module_id, context=None):
        '''
        Function that controls the change in the asset code.
        @param cr: database cursor
        @param uid: current user id
        @type uid: integer
        @param category_id: the identifier of the asset category entered by the user
        @type category_id: integer
        @param code: the asset code entered by the user
        @type code: char
        @param asset_module_id: the identifier of the module if the asset belongs to one
        @type asset_module_id: integer
        @param context: (optional) context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        @type context: dictionary
        @return: Returns a dict that contains definition for inventory_number field.
        '''
        res = {'value': {}}
        asset_category_obj = self.pool.get('account.asset.category')
        if not asset_module_id:
            if code and category_id:
                category_obj = asset_category_obj.browse(cr, uid, category_id, context=context)
                res['value'] = {
                    'inventory_number': category_obj.code + '-' + code,
                }
        return res

    def onchange_area(self, cr, uid, ids, area_id, context=None):
        '''
        Function that controls the change in the responsibility area.
        @param cr: database cursor
        @param uid: current user id
        @type uid: integer
        @param area_id: the identifier of the responsibility area entered by the user
        @type area_id: integer
        @param context: (optional) context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        @type context: dictionary
        @return: Returns a dict that contains definition for receiver_name field.
        '''
        res = {'value': {}, 'domain': {}}
        asset_area_obj = self.pool.get('df.resp.area')
        employee_ids = []
        if area_id:
            area_obj = asset_area_obj.browse(cr, uid, area_id, context=context)
            # Para que solo sea responsable del activo el responsable de un área
            employee_ids.append(area_obj.responsible.id)
            #for employee in area_obj.employee_ids:
            #    employee_ids.append(employee.id)
            #res['value']['receiver_name'] = False
            res['value']['receiver_name'] = area_obj.responsible.id
            res['domain']['receiver_name'] = [('id', 'in', (employee_ids))]
        else:
            res['value']['receiver_name'] = False
            res['domain']['receiver_name'] = ('id', 'in', (False)),
        return res

    def onchange_asset_module_id(self, cr, uid, ids, asset_module_id, area, inventory_number, context=None):
        '''
        Function that controls changes in the asset module.
        @param cr: database cursor
        @param uid: current user id
        @type uid: integer
        @param ids: object id or list of object ids
        @param asset_module_id: the identifier of the asset module entered by the user
        @type asset_module_id: integer
        @param area: the identifier of the responsibility area entered by the user
        @type area: integer
        @param inventory_number: the inventory number of the asset
        @type inventory_number: char
        @param context: (optional) context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        @type context: dictionary
        @return: Returns a dictionary with the definition for some fields related to the asset module.
        @raise Warning: * If the area of the asset module is not the same as the selected area
        '''
        res = {'value': {}, 'domain': {}}
        asset_module_obj = self.pool.get('df.asset.module')
        if asset_module_id:
            asset_module = asset_module_obj.browse(cr, uid, asset_module_id, context=context)
            if area and area != asset_module.area.id:
                if ids:
                    if not context.get('initial_load'):
                        res['value']['asset_module_id'] = self.browse(cr, uid, ids, context)[0].asset_module_id.id
                    else:
                        res['value']['asset_module_id'] = False
                else:
                    res['value']['asset_module_id'] = False
                warning = {'title': _('Warning!'),
                               'message': _('You must select a module that is in the same area.')}
                res['warning']= warning
            else:
                res['value']['code'] = asset_module.code
                res['value']['inventory_number'] = asset_module.inventory_number
                res['value']['area'] = asset_module.area.id
                res['value']['receiver_name'] = asset_module.receiver_name.id
        else:
            if ids:
                account_asset_assets = False
                if not context.get('initial_load'):
                    account_asset_assets = self.browse(cr, uid, ids, context)[0]
                if account_asset_assets:
                    if account_asset_assets.inventory_number != inventory_number:
                        res['value']['code'] = account_asset_assets.code
                        res['value']['inventory_number'] = account_asset_assets.inventory_number
                    else:
                        res['value']['code'] = False
                        res['value']['inventory_number'] = False
                else:
                    res['value']['code'] = False
                    res['value']['inventory_number'] = False
            else:
                res['value']['code'] = False
                res['value']['inventory_number'] = False

        return res

    def unlink(self, cr, uid, ids, context=None):
        '''
        Redeploying the function 'unlink' to validate some \
        data before deleting the asset.
        @param cr: database cursor
        @param uid: current user id
        @type uid: integer
        @param ids: object id or list of object ids
        @param context: (optional) context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        @type context: dictionary
        @return: Returns the function 'unlink' with the id of the asset to be deleted.
        @raise Error: * If the state of the asset is different from 'draft'
        @raise Error: * If the asset is part of a module
        @raise Error: * If movements to the asset has been 'confirmed'
        @raise Warning: * If the asset has lines depreciation
        '''
        depreciation_lin_obj = self.pool.get('account.asset.depreciation.line')
        move_asset_obj = self.pool.get('df.asset.move')
        for id in ids:
            account_asset_assets = self.browse(cr, uid, id, context=context)
            if account_asset_assets.state != 'draft':
                raise osv.except_osv(_('Error !'), _('Can not delete your assets once confirmed high.'))
            elif account_asset_assets.asset_module_id:
                raise osv.except_osv(_('Error !'), _('The asset can not be deleted because it is part of a module.'))
            move_asset_ids = move_asset_obj.search(cr, uid, [('account_asset_asset_id', '=', id), ('state', '=', 'confirmed')])
            if move_asset_ids:
                raise osv.except_osv(_('Error !'), _('You can not remove the asset with move in confirmed state.'))
            depreciation_line_ids = depreciation_lin_obj.search(cr, uid, [('asset_id', '=', id)])
            old_depreciation_line_ids = depreciation_lin_obj.search(cr, uid,
                                                                    [('asset_id', '=', id), ('move_id', '=', False)])

            if len(old_depreciation_line_ids) == len(depreciation_line_ids):
                depreciation_lin_obj.unlink(cr, uid, old_depreciation_line_ids, context=context)
            else:
                raise osv.except_osv(_('Warning !'), _('You can not remove the assets with depreciation line.'))

        return super(account_asset_asset, self).unlink(cr, uid, ids, context=context)

    def period_depreciation_line(self, cr, uid, ids, context=None):
        '''
        Function that performs the monthly depreciation of selected assets.
        @param cr: database cursor
        @param uid: current user id
        @type uid: integer
        @param ids: object id or list of object ids
        @param context: (optional) context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        @type context: dictionary
        @return: Returns True.
        @raise Error: * If there is no selected assets
        @raise Error: * If selected assets are not depreciated in the month
        '''
        context = {}
        user = self.pool.get('res.users').browse(cr, uid, uid, context=context)
        context.update({'lang': user.context_lang})
        if ids == []:
            raise osv.except_osv(_('Error'), _('You must choose at least one record.'))
        else:
            period_obj = self.pool.get('account.period')
            depreciation_line_obj = self.pool.get('account.asset.depreciation.line')
            now_date = datetime.now()
            #period_ids = period_obj.find(cr, uid, now_date, context=context)
            #period_objs = period_obj.browse(cr, uid, period_ids[0], context)
            initial_date = datetime(now_date.year, now_date.month, 1)
            depreciation_line_ids = []
            assets = self.browse(cr, uid, ids, context=context)
            for asset in assets:
                if not asset.asset_module_id:
                    is_depreciation = False
                    depreciation_line_id = -1
                    for depreciation in asset.depreciation_line_ids:
                        if datetime.strptime(depreciation.depreciation_date,
                                             '%Y-%m-%d') == initial_date and depreciation.state == 'draft':
                            is_depreciation = True
                            depreciation_line_id = depreciation.id
                    if is_depreciation and asset.state in ('open', 'idler'):
                        depreciation_line_ids.append(depreciation_line_id)
                    else:
                        raise osv.except_osv(_('Error'), _('There are assets that are not depreciated in the month.'))
                else:
                    raise osv.except_osv(_('Error'), _('You can not depreciate assets of a module, the module must depreciate.'))
            if depreciation_line_ids:
                for depreciation_line_id in depreciation_line_ids:
                    wf_service = netsvc.LocalService("workflow")
                    wf_service.trg_validate(uid, 'account.asset.depreciation.line',
                    depreciation_line_id, 'move_ready', cr)
        return True

    def validate(self, cr, uid, ids, context=None):
        '''
        Redeploying the function 'validate' to create a resource for asset.
        @param cr: database cursor
        @param uid: current user id
        @type uid: integer
        @param ids: object id or list of object ids
        @param context: (optional) context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        @type context: dictionary
        @return: Returns the function 'validate'.
        '''
        if isinstance(ids,(int,long)):
            asset_data = self.browse(cr, uid, [ids], context=context)
        else:
            asset_data = self.browse(cr, uid, ids, context=context)
        if not asset_data[0].asset_resource:
            resource_obj = self.pool.get('df.resource')
            resource_category_obj = self.pool.get('df.resource.category')
            res_cat_id = resource_category_obj.search(cr, uid, [('code', '=', 'AFT')])
            code = asset_data[0].inventory_number
            if asset_data[0].asset_module_id:
                account_asset_asset_ids = self.search(cr, uid, [('asset_module_id', '=', asset_data[0].asset_module_id.id)])
                i = 0
                for account_asset_asset_id in account_asset_asset_ids:
                    if i > 0:
                        resource_ids = resource_obj.search(cr, uid, [('code', '=', asset_data[0].inventory_number + '-' + str(i))])
                        if not resource_ids:
                            continue
                    else:
                        resource_ids = resource_obj.search(cr, uid, [('code', '=', asset_data[0].inventory_number)])
                        if not resource_ids:
                            continue
                    i += 1
                if i > 0:
                    code = code + '-' + str(i)
            vals_resource = {
                'name': asset_data[0].name + asset_data[0].code,
                'code': code,
                'resource_type': 'material',
                'general_descriptions': asset_data[0].note,
                'category_tool_id': res_cat_id[0],
                'technical_state': 'neither',
                'active': True
            }
            resource_id = resource_obj.create(cr, uid, vals_resource, context=context)
            return self.write(cr, uid, ids, {'state': 'open', 'asset_resource': resource_id}, context=context)
        return super(account_asset_asset, self).validate(cr, uid, ids, context=context)

    def move_idler(self, cr, uid, ids, context=None):
        '''
        This function move_idler: Function that changes the state of the\
        asset and is used by Workflow Transitions.
        @param cr: database cursor
        @param uid: current user id
        @type uid: integer
        @param ids: object id or list of object ids
        @param context: (optional) context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        @type context: dictionary
        @return: Returns the function 'write' with the new state.
        '''
        return self.write(cr, uid, ids, {'state': 'idler'}, context=context)

    def move_draft(self, cr, uid, ids, context=None):
        '''
        This function move_draft: Function that changes the state of the\
        asset and is used by Workflow Transitions.
        @param cr: database cursor
        @param uid: current user id
        @type uid: integer
        @param ids: object id or list of object ids
        @param context: (optional) context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        @type context: dictionary
        @return: Returns the function 'write' with the new state.
        '''
        return self.write(cr, uid, ids, {'state': 'draft'}, context=context)

    def move_close(self, cr, uid, ids, context=None):
        '''
        This function move_close: Function that changes the state of the\
        asset and is used by Workflow Transitions.
        @param cr: database cursor
        @param uid: current user id
        @type uid: integer
        @param ids: object id or list of object ids
        @param context: (optional) context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        @type context: dictionary
        @return: Returns the function 'write' with the new state.
        '''
        return self.write(cr, uid, ids, {'state': 'close'}, context=context)

    def create(self, cr, uid, vals, context=None):
        '''
        This function create: Redeploying the function 'create' to \
        change some data from the asset category and the asset module if necessary.
        @param cr: database cursor
        @param uid: current user id
        @type uid: integer
        @param vals: the current values for all fields to save
        @param context: (optional) context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        @type context: dictionary
        @return: Returns the identifier of the asset created​​.
        '''
        asset_category_obj = self.pool.get('account.asset.category')
        df_asset_module_obj = self.pool.get('df.asset.module')
        if vals.get('category_id', False):
            category_obj = asset_category_obj.browse(cr, uid, vals['category_id'], context=context)
            if category_obj:
                #if vals.get('code') and :
                #    vals['inventory_number'] = category_obj.code + '-' + vals['code']
                if vals.get('method_end', False):
                    if category_obj.method_end < vals['method_end']:
                        asset_category_obj.write(cr, uid, category_obj.id, {'method_end': vals['method_end']})
        if vals.get('asset_module_id', False):
            df_asset_module = df_asset_module_obj.browse(cr, uid, vals['asset_module_id'], context=context)
            if not df_asset_module.account_asset_asset_ids:
                vals['bigger_permanence'] = True
        asset_id = super(account_asset_asset, self).create(cr, uid, vals, context=context)
        if vals.get('asset_module_id', False):
            df_asset_module = df_asset_module_obj.browse(cr, uid, vals['asset_module_id'], context=context)
            #purchase_value = vals.get('purchase_value', False) + df_asset_module.purchase_value
            #value_amount_depreciation = 0.0 + df_asset_module.value_amount_depreciation
            #if vals.get('value_amount_depreciation', False):
            #    value_amount_depreciation = vals.get('value_amount_depreciation', False) + df_asset_module.value_amount_depreciation
            if vals.get('bigger_permanence', False):
                depreciation_tax = vals.get('depreciation_tax', False)
                depreciation_date= vals.get('depreciation_date', False)
                bigger_permanence_asset = asset_id
                df_asset_module_obj.write(cr, uid, df_asset_module.id, {'depreciation_tax': depreciation_tax,
                    'depreciation_date':depreciation_date, 'bigger_permanence_asset': bigger_permanence_asset},context=context)
        return asset_id

    def write(self, cr, uid, ids, vals, context=None):
        '''
        Update records from the asset category and the asset module if necessary
        @param cr: database cursor
        @param uid: current user id
        @type uid: integer
        @param ids: object id or list of object ids
        @param vals: field values to update
        @type vals: dictionary
        @param context: (optional) context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        @type context: dictionary
        @return: id of asset updated
        '''
        asset_category_obj = self.pool.get('account.asset.category')
        asset_module_obj = self.pool.get('df.asset.module')
        if isinstance(ids, (int, long)):
            asset_data = self.browse(cr, uid, [ids], context=context)
        else:
            asset_data = self.browse(cr, uid, ids, context=context)

        if vals.get('asset_module_id', False):
            df_asset_module = asset_module_obj.browse(cr, uid, vals['asset_module_id'], context=context)
            if not df_asset_module.account_asset_asset_ids:
                vals['bigger_permanence'] = True
                depreciation_tax = asset_data[0].depreciation_tax
                if vals.get('depreciation_tax', False):
                    depreciation_tax = vals.get('depreciation_tax', False)
                depreciation_date = asset_data[0].depreciation_date
                if vals.get('depreciation_date', False):
                    depreciation_date = vals.get('depreciation_date', False)
                bigger_permanence_asset = asset_data[0].id
                asset_module_obj.write(cr, uid, df_asset_module.id, {'depreciation_tax': depreciation_tax,
                    'depreciation_date':depreciation_date, 'bigger_permanence_asset': bigger_permanence_asset}, context=context)
        category_id = asset_data[0].category_id.id
        if vals.get('category_id'):
            category_id = vals['category_id']
        if category_id:
            if isinstance(asset_data[0].category_id.id,(int,long)):
                category_obj = asset_category_obj.browse(cr, uid, [category_id], context=context)
            else:
                category_obj = asset_category_obj.browse(cr, uid, category_id, context=context)
        #category_obj = asset_category_obj.browse(cr, uid, category_id, context=context)
        if 'code' in vals.keys() and not 'inventory_number' in vals.keys():
            if 'category_id' in vals.keys():
                if isinstance(vals['category_id'], (int, long)):
                    category_id =[vals['category_id']]
                else:
                    category_id = vals['category_id']
                category_obj = asset_category_obj.browse(cr, uid, category_id, context=context)
                vals['inventory_number'] = category_obj[0].code + '-' + vals['code']

        if vals.get('method_end', False):
            if not category_obj[0].method_end:
                asset_category_obj.write(cr, uid, category_obj[0].id, {'method_end': vals['method_end']})
            elif category_obj[0].method_end < vals['method_end']:
                asset_category_obj.write(cr, uid, category_obj[0].id, {'method_end': vals['method_end']})

        if vals.get('depreciation_tax', False) and vals.get('depreciation_date', False) and not vals.get('method_end', False):
            method_end = self.method_end(cr, uid, vals['depreciation_date'], vals['depreciation_tax'],
                                         asset_data[0].purchase_value, asset_data[0].value_amount_depreciation, context=None)
            vals['method_end'] = method_end
        elif vals.get('depreciation_tax', False) and not vals.get('method_end', False):
            method_end = self.method_end(cr, uid, asset_data[0].depreciation_date, vals['depreciation_tax'],
                                         asset_data[0].purchase_value, asset_data[0].value_amount_depreciation, context=None)
            vals['method_end'] = method_end
        elif vals.get('depreciation_date', False) and not vals.get('method_end', False):
            method_end = self.method_end(cr, uid, vals['depreciation_date'],asset_data[0].depreciation_tax,
                                         asset_data[0].purchase_value, asset_data[0].value_amount_depreciation, context=None)
            vals['method_end'] = method_end
        if vals.get('asset_module_id', False) or asset_data[0].asset_module_id:
            if not vals.get('asset_module_id', True):
                if not vals.get('asset_module_id', False):
                    vals['code'] = False
                    vals['inventory_number'] = False
                if not context.get('unlink_asset_module', False):
                    #purchase_value_module = asset_data[0].asset_module_id.purchase_value - asset_data[0].purchase_value
                    #value_amount_depreciation_module = asset_data[0].asset_module_id.value_amount_depreciation - asset_data[0].value_amount_depreciation
                    if asset_data[0].bigger_permanence:
                       vals['bigger_permanence'] = False
                    asset_module_obj.write(cr, uid, asset_data[0].asset_module_id.id, {'bigger_permanence_asset':False}, context=context)
                else:
                    context['unlink_asset_module'] = False
            elif vals.get('asset_module_id', False):
                asset_module = asset_module_obj.browse(cr, uid, vals['asset_module_id'], context)
                if asset_data[0].asset_module_id:
                    if not asset_module.account_asset_asset_ids:
                        if vals.get('depreciation_tax', False):
                            depreciation_tax = vals.get('depreciation_tax', False)
                        else:
                            depreciation_tax= asset_data[0].depreciation_tax
                        if vals.get('depreciation_date', False):
                            depreciation_date = vals.get('depreciation_date', False)
                        else:
                            depreciation_date= asset_data[0].depreciation_date

                        bigger_permanence_asset = asset_data[0].id
                        vals['bigger_permanence'] = True
                        asset_module_obj.write(cr, uid, vals['asset_module_id'], {'depreciation_tax': depreciation_tax,
                                                'depreciation_date': depreciation_date, 'bigger_permanence_asset': bigger_permanence_asset}, context=context)
                #asset_module_obj.write(cr, uid, vals['asset_module_id'], {'purchase_value':purchase_value_module,
                #                                'value_amount_depreciation':value_amount_depreciation_module}, context=context)
                if asset_data[0].asset_module_id:
                    if asset_data[0].bigger_permanence:
                        vals['bigger_permanence'] = False
                    #purchase_value_module1 = asset_data[0].asset_module_id.purchase_value - asset_data[0].purchase_value
                    #value_amount_depreciation_module1 = asset_data[0].asset_module_id.value_amount_depreciation - asset_data[0].value_amount_depreciation
                    asset_module_obj.write(cr, uid, asset_data[0].asset_module_id.id, {'bigger_permanence_asset':False}, context=context)

        if vals.get('state', False):
            if vals['state'] == 'close':
                vals['close_date'] = time.strftime('%Y-%m-%d')
        if asset_data:
            if vals.get('receiver_name', False) and context.get('move', False) == False and asset_data[0].initial_load_id == False and asset_data[0].asset_module_id== False:
                if asset_data[0].receiver_name != vals.get('receiver_name'):
                    asset_move_obj = self.pool.get('df.asset.move')
                    asset_move_category_obj = self.pool.get('df.asset.move.category')
                    id_cat = asset_move_category_obj.search(cr, uid, [('code', '=', '10')])
                    _area = asset_data[0].area.id
                    asset_values = {
                        'account_asset_asset_id': ids[0],
                        'asset_move_category_id': id_cat[0],
                        'asset_move_category_code': '10',
                        'date': time.strftime('%Y-%m-%d'),
                        'receiver_name': vals.get('receiver_name'),
                        'reception_area': _area,
                        'emission_date': time.strftime('%Y-%m-%d'),
                        'move_group_type': 'ninguno',
                        'depreciation_date': asset_data[0].depreciation_date,
                    }
                    id_move = asset_move_obj.create(cr, uid, asset_values, context=context)
                    asset_move_obj.confirm(cr, uid, [id_move], context=context)
            if vals.get('tec_state', False) and context.get('move', False) == False and asset_data[0].initial_load_id == False:
                if asset_data[0].tec_state != vals.get('tec_state'):
                    asset_move_obj = self.pool.get('df.asset.move')
                    asset_move_category_obj = self.pool.get('df.asset.move.category')
                    id_cat = asset_move_category_obj.search(cr, uid, [('code', '=', '26')])
                    _area = asset_data[0].area.id
                    receiver_name = asset_data[0].receiver_name.id
                    asset_values = {
                        'account_asset_asset_id': ids[0],
                        'asset_move_category_id': id_cat[0],
                        'asset_move_category_code': '10',
                        'date': time.strftime('%Y-%m-%d'),
                        'receiver_name': receiver_name,
                        'reception_area': _area,
                        'emission_date': time.strftime('%Y-%m-%d'),
                        'move_group_type': 'ninguno',
                        'depreciation_date': asset_data[0].depreciation_date,
                        'tec_state': vals.get('tec_state')
                    }
                    id_move = asset_move_obj.create(cr, uid, asset_values, context=context)
                    asset_move_obj.confirm(cr, uid, [id_move], context=context)
        asset_id_update = super(account_asset_asset, self).write(cr, uid, ids, vals, context=context)

        return asset_id_update

    def asset_module_unlink(self, cr, uid, ids, context=None):
        '''
        Function that shows a wizard to unlink an asset of the module.
        @param cr: the current row, from the database cursor
        @param uid: current user id
        @type uid: integer
        @param ids:  object id or list of object ids
        @param context: context arguments, like lang, time zone
        @return: Returns the form view of the model 'df.asset.module.unlink'.
        '''
        data_obj = self.pool.get('ir.model.data')
        id2 = data_obj._get_id(cr, uid, 'df_asset', 'view_df_asset_module_unlink')
        if id2:
            id2 = data_obj.browse(cr, uid, id2, context=context).res_id

        return {
                'view_type': 'form',
                'view_mode': 'form',
                'res_model': 'df.asset.module.unlink',
                'views': [(id2, 'form'), (False, 'tree'), (False, 'calendar'), (False, 'graph')],
                'type': 'ir.actions.act_window',
                'target': 'new',
                'context': {'account_asset_asset_id': ids[0]}
           }


    _defaults = {
        'method_time': 'end',
        'method_period': 1,
        'asset_category_code': '-1',
        'state': 'draft',
        'method_progress_factor': 0.3,
        'rented_asset': False,
        'asset_repair': False,

    }

account_asset_asset()


class account_asset_history(osv.osv):
    '''
    Solution of the Company 'Desoft' to extension the asset history class through \
    the inheritance extension to the original class whit name account_asset_history \
    developed in 'OpenERP'.Are added important attributes to correctly configure the assets history.
    '''
    _name = 'account.asset.history'
    _inherit = 'account.asset.history'
    _description = 'Asset history'

    def _get_asset_initial_load(self, cr, uid, ids, name, args, context=None):
        '''
        Function that gives the assets that come from initial load.
        @param cr: the current row, from the database cursor
        @param uid: current user id
        @type uid: integer
        @param ids:  object id or list of object ids
        @param context: (optional) context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        @type context: dictionary
        @return: Returns a dictionary with the id of assets initial load.

        '''
        res = {}
        for line in self.browse(cr, uid, ids, context=context):
            res[line.id] = False
            if line.asset_id.initial_load_id:
                res[line.id] = line.asset_id.initial_load_id.id
        return res

    _columns = {
        'asset_id': fields.many2one('account.asset.asset', 'Asset',),
        'initial_value': fields.float('Initial Value '),
        'input_value': fields.float('Input Value '),
        'output_value': fields.float('Output Value '),
        'now_value': fields.float('Now value '),
        'year_depreciation_tax': fields.float('Year depreciation'),
        'amount_depreciation_month': fields.float('Month depreciation'),
        'amount_depreciation_accum': fields.float('Accumulate depreciation'),
        'sequence': fields.char('Sequence of the history', size=20),
        'inventory_number': fields.char("Inventory number", size=20),
        'move_id': fields.many2one('df.asset.move', 'Move'),
        'depreciation_id': fields.many2one('account.asset.depreciation.line', 'Depreciation Line'),
        'asset_move_category_id': fields.many2one('df.asset.move.category', "Operation type"),
        'operation_name': fields.char("Operation name", size=255),
        'asset_module_id': fields.many2one('df.asset.module', 'Asset Module'),
        'emission_number': fields.char("Number of model", size=255),
        'asset_initial_load_id': fields.function(_get_asset_initial_load, type='integer', method=True, store=False),
        'company_id': fields.many2one('res.company', 'Company'),
        'asset_or_module': fields.char("Module Asset and Asset", size=255),
    }
    _order = 'date asc'

    _defaults = {
#         'sequence': _sequence,
        'company_id': lambda self, cr, uid, context: self.pool.get('res.company')._company_default_get(cr, uid,
                                                                                                       'account.asset.asset',
                                                                                                       context=context),
        'sequence': lambda self, cr, uid, context={}: self.pool.get('ir.sequence').get(cr, uid,
                                                                                       'asset_history_sequence'),
    }


account_asset_history()


class df_asset_control(osv.osv):
    '''
    This class save all the movements of assets that not accounted
    '''
    _name = 'df.asset.control'
    _order = 'date desc'
    #_rec_name = 'asset'
    _columns = {
        'company_id': fields.many2one('res.company', 'Company', readonly=True),
        'area_id': fields.many2one('df.resp.area', 'Responsibility area', readonly=True),
        'area_code': fields.related('area_id', 'code', type='char', string='Area Code', readonly=True),
        'responsible': fields.many2one('hr.employee', 'Responsible'),
        'asset_id': fields.many2one('account.asset.asset', 'Asset', readonly=True),
        'asset_module_id': fields.many2one('df.asset.module', 'Asset Module', readonly=True),
        'inventory_number': fields.char('Number inventory', size=16, readonly=True),
        'purchase_value': fields.float('Acquisition value', readonly=True),
        'move_id': fields.many2one('df.asset.move', 'Move', readonly=True),
        'asset_move_type_id': fields.many2one('df.asset.move.category', "Operation type", readonly=True),
        'sequence': fields.char('Sequence of the control', size=20, readonly=True),
        'date': fields.datetime('Emission Date', help="Date of emission or update", readonly=True),
        'discharge_date': fields.date('Discharge Date', help="Date you discharge your assets", readonly=True),
        'close_date': fields.date('Close Date', help="Close Date", readonly=True),
        'description': fields.text('Description', readonly=True),
        'who_elaborate_model': fields.char('Whose name that makes the model', size=255, readonly=True),
        'who_approve_model': fields.many2one('hr.employee', 'Whose name approving the model'),
        'tec_state': fields.many2one('df.technical.state', 'State technical asset'),
    }
    _defaults = {
        'company_id': lambda self, cr, uid, context: self.pool.get('res.company')._company_default_get(cr, uid,
                                                                                                       'account.asset.asset',
                                                                                                       context=context),
        'sequence': lambda self, cr, uid, context={}: self.pool.get('ir.sequence').get(cr, uid,
                                                                                       'asset_control_sequence'),
    }

df_asset_control()



