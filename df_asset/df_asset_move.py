# -*- coding: utf-8 -*-
import time
from datetime import datetime
from osv import fields, osv, orm
from openerp.osv import fields, osv
from openerp.tools.translate import _
import decimal_precision as dp
import netsvc
from dateutil.relativedelta import relativedelta
from lxml import etree

class df_technical_state(osv.osv):
    """
    Class purpose:
        - Desoft solution to determine the technical state which has the assets

    Model Fields:
        - state: { type: (char), help: (State) }

        - description: { type: (text), help: (IDescription) }
    """
    _name = "df.technical.state"
    _rec_name = 'state'
    _columns = {
        'state': fields.char('State', help="Show the state that have the asset", size=30, required=True),
        'description': fields.text('Description'),
    }


df_technical_state()


class df_asset_move_category(osv.osv):
    """
    Class purpose:
        - Desoft solution to determine the different movements that are made to assets

    Model Fields:
        - name: { type: (char), help: (Operation type) }

        - code: { type: (char), help: (Code) }

        - groups: { type: (selecction), values: (Alta, Baja, Ninguno), help: (Groups) }


    """
    _name = "df.asset.move.category"
    _description = "Operation Type"

    _columns = {
        'name': fields.char('Operation type', size=255, required=True, translate=True),
        'code': fields.char('Code', size=30, required=True),
        'groups': fields.selection([('alta', 'Alta'), ('baja', 'Baja'), ('ninguno', 'Ninguno')], 'Groups'),
    }


df_asset_move_category()


class account_move(osv.osv):
    """
    Class purpose:
        - Desoft solution to validate input accounting entries according to their\
          nature

    Type of inheritances used:
        - Class Inheritance.

    Inheritance Purpose:
        - Used to extend the functionalities of the Move of OpenERP.

    Inherited model:
        - account.move

    Model Fields:
        - df_asset_move_id: { type: (many2one), help: (Asset move) }
    """
    _name = 'account.move'
    _inherit = 'account.move'
    _columns = {
        'df_asset_move_id': fields.many2one('df.asset.move', 'Asset move'),
    }

    def post(self, cr, uid, ids, context=None):

        ret = super(account_move, self).post(cr, uid, ids, context=context)
        if ret:
            self.post_asset_move(cr, uid, ids, context=context)
        return ret

    def post_asset_move(self, cr, uid, ids, context=None):

        for _account_move in self.browse(cr, uid, ids, context=context):
                asset_move_obj = self.pool.get('df.asset.move')
                asset_obj = self.pool.get('account.asset.asset')
                asset_module_obj = self.pool.get('df.asset.module')
                month_depreciation_entries_obj = self.pool.get('df.monthly.depreciation.entries')
                month_entries_line_obj = self.pool.get('df.monthly.depreciation.entries.lines')
                period_obj = self.pool.get('account.period')
                history_obj = self.pool.get('account.asset.history')
                depreciation_lin_obj = self.pool.get('account.asset.depreciation.line')
                move_category_obj = self.pool.get('df.asset.move.category')
                if _account_move.df_asset_move_id:
                    asset_move_ids = asset_move_obj.search(cr, uid, [('last_account_move','=',_account_move.id)], context=context)

                    asset_move = _account_move.df_asset_move_id
                    if asset_move.asset_module_id:
                        # asset_module_id = asset_move.account_asset_asset_id.id
                        # asset_module = asset_module_obj.browse(cr, uid, asset_module_id, context=context)
                        self.post_module(cr, uid, _account_move, context=context)
                    elif asset_move.account_asset_asset_id:
                        asset_id = asset_move.account_asset_asset_id.id
                        asset = asset_obj.browse(cr, uid, asset_id, context=context)
                        asset_code = asset.code
                        asset_name = asset.name
                        asset_category = asset.category_id.name
                        asset_company = asset.company_id.id
                        asset_method_time = asset.method_time
                        asset_method_number = asset.method_number
                        asset_method_period = asset.method_period
                        asset_method_end = asset.method_end
                        asset_purchase_value = asset.purchase_value
                        asset_inventory_number = asset.inventory_number
                        operation_code = asset_move.asset_move_category_id.code
                        operation_groups = asset_move.asset_move_category_id.groups
                        asset_module_id =  False
                        if asset.asset_module_id:
                            asset_module_id = asset.asset_module_id.id

                        if operation_code in ['01', '19', '09', '11', '12', '13', '16', '17', '18', '04', '05', '06',
                                              '03', '20', '25', '07']:
                            # check_h = False
                            # if len(asset_move.account_move_ids) == 1:
                            #     check_h = True
                            # else:
                            #     contacm = 0
                            #     for acm in asset_move.account_move_ids:
                            #         if acm.state == 'posted':
                            #             contacm += 1
                            #     if contacm == 2:
                            #         check_h = True
                            #
                            # if check_h:
                            if asset_move_ids:
                                operation_date = asset_move.date

                                period_ids = period_obj.find(cr, uid, operation_date, context=context)

                                period_objs = period_obj.browse(cr, uid, period_ids, context=context)
                                depreciation_line_ids = depreciation_lin_obj.search(cr, uid,
                                                                                    [('depreciation_date', '=',
                                                                                      period_objs[0].date_start),
                                                                                     ('asset_id', '=', asset_id),
                                                                                     ('move_id', '!=', False)])
                                depreciation_objs = depreciation_lin_obj.browse(cr, uid, depreciation_line_ids, context=context)
                                now_value = asset.value_residual
                                year_depreciation_tax = 0
                                amount_depreciation_month = 0
                                amount_depreciation_accum = 0
                                #if depreciation_objs:
                                #    if self.browse(cr, uid, depreciation_objs[0].move_id, context=context).state == 'posted':
                                #        now_value = depreciation_objs[0].remaining_value
                                #        year_depreciation_tax = depreciation_lin_obj.compute_year_depreciation_tax(cr, uid,
                                #                                                                                   asset_id,
                                #                                                                                   context=context)
                                #        amount_depreciation_month = depreciation_objs[0].amount
                                #        amount_depreciation_accum =  asset.purchase_value - depreciation_objs[0].remaining_value
                                input_value = 0
                                output_value = 0
                                initial_value = 0
                                if operation_groups == 'alta':
                                    input_value = asset_purchase_value
                                    initial_value = asset_purchase_value
                                elif operation_groups == 'baja':
                                    output_value = asset_purchase_value
                                elif operation_code == '13':
                                    valuation_amount = asset_move.valuation_amount
                                    if valuation_amount > asset.old_purchase_value:
                                        input_value = valuation_amount - asset.old_purchase_value
                                    else:
                                        output_value = asset.old_purchase_value - valuation_amount
                                history_vals = {
                                    'asset_id': asset_id,
                                    'company_id': asset_company,
                                    'name': asset_move.asset_move_category_id.name + '-' + str(
                                        asset_move.emission_number) + '-' + asset_code + '-' + asset_name,
                                    'asset_or_module': asset_category + '/' + asset_name + '-' + asset_code,
                                    'method_time': asset_method_time,
                                    'method_number': asset_method_number,
                                    'method_period': asset_method_period,
                                    'method_end': asset_method_end,
                                    'user_id': uid,
                                    'date': time.strftime('%Y-%m-%d'),
                                    'initial_value': asset_purchase_value,
                                    'input_value': input_value,
                                    'output_value': output_value,
                                    'now_value': now_value,
                                    #'year_depreciation_tax': year_depreciation_tax,
                                    #'amount_depreciation_month': amount_depreciation_month,
                                    #'amount_depreciation_accum': amount_depreciation_accum,
                                    'inventory_number': asset_inventory_number,
                                    'move_id': asset_move.id,
                                    'asset_move_category_id': asset_move.asset_move_category_id.id,
                                    'operation_name': asset_move.asset_move_category_id.name,
                                    'asset_module_id':asset_module_id,
                                    'emission_number':asset_move.emission_number
                                   # 'date': time.strftime('%Y-%m-%d'),
                                }
                                history_obj.create(cr, uid, history_vals, context=context)
                        if asset_move.asset_move_category_id.groups == 'alta':
                            if not asset_module_id:
                                month_depreciation_entries_obj.create(cr, uid, {'asset_id':asset_id,'date_high': asset_move.reception_date}, context)
                            elif asset.asset_module_id.state == 'open':
                                create_month_depreciation_module = month_depreciation_entries_obj.search(cr, uid, [('asset_module_id', '=', asset.asset_module_id.id)])
                                if not create_month_depreciation_module:
                                    month_depreciation_entries_obj.create(cr, uid, {'asset_module_id':asset.asset_module_id.id,'date_high': asset.asset_module_id.date_high}, context)
                        if asset_move.asset_move_category_id.groups == 'baja':
                            if not asset_module_id:
                                month_depreciation_entries_ids = month_depreciation_entries_obj.search(cr, uid, [('asset_id', '=', asset_id)])
                                month_depreciation_entries_obj.write(cr, uid, month_depreciation_entries_ids, {'date_low': asset_move.date}, context=context)
                            elif asset.asset_module_id.state == 'close':
                                month_depreciation_entries_ids = month_depreciation_entries_obj.search(cr, uid, [('asset_module_id', '=', asset_module_id)])
                                month_depreciation_entries_obj.write(cr, uid, month_depreciation_entries_ids, {'date_low': asset.asset_module_id.date_low}, context=context)

                else:
                    depreciation_line_ids = depreciation_lin_obj.search(cr, uid, [('move_id', '=', _account_move.id)])
                    if depreciation_line_ids:
                        depreciation_ids = depreciation_lin_obj.browse(cr, uid, depreciation_line_ids, context=context)
                        if depreciation_ids:
                            if depreciation_ids[0].asset_id:
                                asset_id = depreciation_ids[0].asset_id.id
                                asset = asset_obj.browse(cr, uid, asset_id, context=context)
                                is_asset = True
                                move_category_id = move_category_obj.search(cr, uid, [('code', '=', '24')])
                                df_month_obj = self.pool.get('df.month.planning')
                                df_months = []
                                df_month_ids = df_month_obj.search(cr, uid, [('number','=',depreciation_ids[0].depreciation_date[5:7])])
                                if df_month_ids:
                                    df_months = df_month_obj.browse(cr, uid, df_month_ids, context=context)
                                    month_depreciation_entries_ids = month_depreciation_entries_obj.search(cr, uid, [('asset_id', '=', asset_id)])
                                    if month_depreciation_entries_ids:
                                        month_entries_line_obj.create(cr, uid, {'month_line':df_months[0].id,
                                        'depreciation_entries_id':month_depreciation_entries_ids[0],
                                        'depreciation_value': depreciation_ids[0].amount,'year':depreciation_ids[0].depreciation_date[:4] }, context=context)
                                if df_months[0].finish_year:
                                    depreciation_date = datetime.strptime(depreciation_ids[0].depreciation_date,'%Y-%m-%d')
                                    year_depreciation_tax1 = depreciation_lin_obj.compute_year_depreciation_tax(cr, uid,
                                                                                                                    asset_id,False,depreciation_date,
                                                                                                                    context=context),
                                    history_vals = {
                                        'asset_id': asset_id,
                                        'name': "Depreciation annual: " + depreciation_ids[0].name,
                                        'asset_or_module': asset.category_id.name + '/' + asset.name + '-' + asset.code,
                                        'method_time': asset.method_time,
                                        'method_number': asset.method_number,
                                        'method_period': asset.method_period,
                                        'method_end': asset.method_end,
                                        'user_id': uid,
                                        'date': time.strftime('%Y-%m-%d'),
                                        #'initial_value': asset.purchase_value,
                                        'now_value': asset.purchase_value - depreciation_ids[0].remaining_value,
                                        'year_depreciation_tax': depreciation_lin_obj.compute_year_depreciation_tax(cr, uid,
                                                                                                                    asset_id, False, depreciation_date,
                                                                                                                    context=context),
                                        #'year_depreciation_tax': year_depreciation_tax1,
                                        'amount_depreciation_month': depreciation_ids[0].amount,
                                        #'amount_depreciation_accum': depreciation_ids[0].remaining_value,
                                        'amount_depreciation_accum': depreciation_ids[0].depreciated_value + depreciation_ids[0].amount,
                                        'inventory_number': asset.inventory_number,
                                        'asset_move_category_id': move_category_id[0],
                                        'operation_name': move_category_obj.browse(cr, uid, move_category_id[0]).name,
                                        'date': time.strftime('%Y-%m-%d'),
                                        'depreciation_id': depreciation_ids[0].id,
                                        #'operation_name': 'Depreciation annual',
                                    }
                                    history_obj.create(cr, uid, history_vals, context=context)
                                # else:
                                #     month_depreciation_entries_ids = month_depreciation_entries_obj.search(cr, uid, [('asset_id', '=', asset_id)])
                                #     if month_depreciation_entries_ids:
                                #         month_entries_line_obj.create(cr, uid, {'month_line':df_months[0].id,
                                #         'depreciation_entries_id':month_depreciation_entries_ids[0],
                                #         'depreciation_value': depreciation_ids[0].amount,'year':depreciation_ids[0].depreciation_date[:4] }, context=context)

                            elif depreciation_ids[0].asset_module_id:
                                self.post_dep_module(cr, uid, depreciation_ids,context=context)
                            #depreciation_lin_obj.set_to_posted(cr, uid, depreciation_line_ids, context=context)
                        wf_service = netsvc.LocalService("workflow")
                        wf_service.trg_validate(uid, 'account.asset.depreciation.line',
                        depreciation_line_ids[0], 'move_posted', cr)

    def post_module(self, cr, uid, _account_move, context=None):

        asset_move_obj = self.pool.get('df.asset.move')
        asset_obj = self.pool.get('account.asset.asset')
        asset_module_obj = self.pool.get('df.asset.module')
        period_obj = self.pool.get('account.period')
        history_obj = self.pool.get('account.asset.history')
        depreciation_lin_obj = self.pool.get('account.asset.depreciation.line')
        move_category_obj = self.pool.get('df.asset.move.category')


        if _account_move.df_asset_move_id:
            asset_move_ids = asset_move_obj.search(cr, uid, [('last_account_move','=',_account_move.id)], context=context)

            asset_move = _account_move.df_asset_move_id
            asset_module_id = asset_move.asset_module_id.id
            asset_module = asset_module_obj.browse(cr, uid, asset_module_id, context=context)

            asset_code = asset_module.code
            asset_name = asset_module.name
            asset_category = asset_module.category_id.name
            asset_company = asset_module.company_id.id
            asset_method_time = asset_module.method_time
            asset_method_number = asset_module.method_number
            asset_method_period = asset_module.method_period
            asset_method_end = asset_module.method_end
            asset_purchase_value = asset_module.purchase_value
            asset_inventory_number = asset_module.inventory_number
            operation_code = asset_move.asset_move_category_id.code
            operation_groups = asset_move.asset_move_category_id.groups

            if operation_code in ['01', '19', '09', '11', '12', '13', '16', '17', '18', '04', '05', '06',
                                  '03', '20', '25']:
                # check_h = False
                # if len(asset_move.account_move_ids) == 1:
                #     check_h = True
                # else:
                #     contacm = 0
                #     for acm in asset_move.account_move_ids:
                #         if acm.state == 'posted':
                #             contacm += 1
                #     if contacm == 2:
                #         check_h = True
                #
                # if check_h:
                if asset_move_ids:
                    operation_date = asset_move.date

                    period_ids = period_obj.find(cr, uid, operation_date, context=context)

                    period_objs = period_obj.browse(cr, uid, period_ids, context)
                    depreciation_line_ids = depreciation_lin_obj.search(cr, uid,
                                                                        [('depreciation_date', '=',
                                                                          period_objs[0].date_start),
                                                                         ('asset_module_id', '=', asset_module_id),
                                                                         ('move_id', '!=', False)])
                    depreciation_objs = depreciation_lin_obj.browse(cr, uid, depreciation_line_ids, context)
                    #now_value = 0
                    #year_depreciation_tax = 0
                    #amount_depreciation_month = 0
                    #amount_depreciation_accum = 0
                    #if depreciation_objs:
                    #    if self.browse(cr, uid, depreciation_objs[0].move_id, context=context).state == 'posted':
                    #        now_value = depreciation_objs[0].remaining_value
                    #        year_depreciation_tax = depreciation_lin_obj.compute_year_depreciation_tax(cr, uid,
                    #                                                                                   asset_module_id ,
                    #                                                                                   context=context)
                    #        amount_depreciation_month = depreciation_objs[0].amount
                    #        amount_depreciation_accum = asset_module.purchase_value - depreciation_objs[0].remaining_value
                    now_value = asset_module.value_residual
                    input_value = 0
                    output_value = 0
                    if operation_groups == 'alta':
                        input_value = asset_purchase_value
                    elif operation_groups == 'baja':
                        output_value = asset_purchase_value
                    elif operation_code == '13':
                        valuation_amount = asset_move.valuation_amount
                        if valuation_amount > asset_module.old_purchase_value:
                            input_value = valuation_amount - asset_module.old_purchase_value
                        else:
                            output_value = asset_module.old_purchase_value - valuation_amount

                    history_vals = {
                        'asset_module_id': asset_move.asset_module_id.id,
                        'company_id': asset_company,
                        'name': asset_move.asset_move_category_id.name + '-' + str(
                            asset_move.emission_number) + '-' + asset_code + '-' + asset_name,
                        'asset_or_module': asset_category + '/' + asset_name + '-' + asset_code,
                        'method_time': asset_method_time,
                        'method_number': asset_method_number,
                        'method_period': asset_method_period,
                        'method_end': asset_method_end,
                        'user_id': uid,
                        #'date': time.strftime('%Y-%m-%d'),
                        'initial_value': asset_purchase_value,
                        'input_value': input_value,
                        'output_value': output_value,
                        'now_value': now_value,
                        #'year_depreciation_tax': year_depreciation_tax,
                        #'amount_depreciation_month': amount_depreciation_month,
                        #'amount_depreciation_accum': amount_depreciation_accum,
                        'inventory_number': asset_inventory_number,
                        'move_id': asset_move.id,
                        'asset_move_category_id': asset_move.asset_move_category_id.id,
                        'operation_name': asset_move.asset_move_category_id.name,
                        'date': time.strftime('%Y-%m-%d'),
                        'emission_number':asset_move.emission_number
                        }
                    history_obj.create(cr, uid, history_vals, context=context)


    def post_dep_module(self, cr, uid, depreciation_ids, context=None):
        asset_module_obj = self.pool.get('df.asset.module')
        asset_obj = self.pool.get('account.asset.asset')
        move_category_obj = self.pool.get('df.asset.move.category')
        depreciation_lin_obj = self.pool.get('account.asset.depreciation.line')
        history_obj = self.pool.get('account.asset.history')
        df_month_obj = self.pool.get('df.month.planning')
        month_depreciation_entries_obj = self.pool.get('df.monthly.depreciation.entries')
        month_entries_line_obj = self.pool.get('df.monthly.depreciation.entries.lines')
        asset_module_id = depreciation_ids[0].asset_module_id.id
        asset_module = asset_module_obj.browse(cr, uid, asset_module_id, context=context)
        move_category_id = move_category_obj.search(cr, uid, [('code', '=', '24')])
        df_months = []
        df_month_ids = df_month_obj.search(cr, uid, [('number', '=', depreciation_ids[0].depreciation_date[5:7])])
        if df_month_ids:
            df_months = df_month_obj.browse(cr, uid, df_month_ids, context=context)
            month_depreciation_entries_ids = month_depreciation_entries_obj.search(cr, uid, [('asset_module_id', '=', asset_module_id)])
            if month_depreciation_entries_ids:
                month_entries_line_obj.create(cr, uid, {'month_line': df_months[0].id,
                    'depreciation_entries_id':month_depreciation_entries_ids[0],
                    'depreciation_value': depreciation_ids[0].amount, 'year': depreciation_ids[0].depreciation_date[:4] }, context=context)

            if df_months[0].finish_year:
                depreciation_date = datetime.strptime(depreciation_ids[0].depreciation_date, '%Y-%m-%d')
                history_vals = {
                    'asset_module_id': asset_module_id,
                    'company_id': asset_module.company_id.id,
                    'name': "Depreciation annual: " + depreciation_ids[0].name,
                    'asset_or_module': asset_module.category_id.name + '/' + asset_module.name + '-' + asset_module.code,
					'method_time': asset_module.method_time,
                    'method_number': asset_module.method_number,
                    'method_period': asset_module.method_period,
                    'method_end': asset_module.method_end,
                    'user_id': uid,
                    #'date': time.strftime('%Y-%m-%d'),
                    #'initial_value': asset_module.purchase_value,
                    'now_value': asset_module.purchase_value - depreciation_ids[0].remaining_value,
                    'year_depreciation_tax': depreciation_lin_obj.compute_year_depreciation_tax(cr, uid,False,
                                                                                                asset_module_id,depreciation_date,
                                                                                                context=context),
                    'amount_depreciation_month': depreciation_ids[0].amount,
                    'amount_depreciation_accum': depreciation_ids[0].depreciated_value + depreciation_ids[0].amount,
                    'inventory_number': asset_module.inventory_number,
                    'asset_move_category_id': move_category_id[0],
                    'operation_name': move_category_obj.browse(cr, uid, move_category_id[0]).name,
                    'date': time.strftime('%Y-%m-%d'),
                    'depreciation_id': depreciation_ids[0].id,
                    }
                history_obj.create(cr, uid, history_vals, context=context)
            # else:
            #      month_depreciation_entries_ids = month_depreciation_entries_obj.search(cr, uid, [('asset_module_id', '=', asset_module_id)])
            #      if month_depreciation_entries_ids:
            #         month_entries_line_obj.create(cr, uid, {'month_line': df_months[0].id,
            #          'depreciation_entries_id':month_depreciation_entries_ids[0],
            #          'depreciation_value': depreciation_ids[0].amount, 'year': depreciation_ids[0].depreciation_date[:4] }, context=context)
        for account_asset_asset in asset_module.account_asset_asset_ids:
            depreciation_line_asset_ids = depreciation_lin_obj.search(cr, uid, [('depreciation_date', '=', depreciation_ids[0].depreciation_date), ('asset_id', '=', account_asset_asset.id)])
            if depreciation_line_asset_ids and account_asset_asset.state == 'open':
                depreciation_line_asset = depreciation_lin_obj.browse(cr, uid, depreciation_line_asset_ids, context)
                value_amount_depreciation_asset = account_asset_asset.value_amount_depreciation + depreciation_line_asset[0].amount
                asset_obj.write(cr, uid, [account_asset_asset.id], {'value_amount_depreciation': value_amount_depreciation_asset}, context)
                depreciation_lin_obj.write(cr, uid, depreciation_line_asset_ids[0],  {'state': 'posted', 'move_id': depreciation_ids[0].move_id.id}, context)

        value_amount_depreciation = asset_module.value_amount_depreciation + depreciation_ids[0].amount
        asset_module_obj.write(cr, uid, asset_module.id,  {'value_amount_depreciation': value_amount_depreciation}, context)

    def unlink(self, cr, uid, ids, context=None):

        depreciation_lin_obj = self.pool.get('account.asset.depreciation.line')
        asset_move_obj = self.pool.get('df.asset.move')

        for _account_move in self.browse(cr, uid, ids, context=context):
            if _account_move:
                depreciation_inst = depreciation_lin_obj.search(cr, uid, [('move_id', '=', _account_move.id)])
                if depreciation_inst:
                    for depreciation in depreciation_lin_obj.browse(cr, uid, depreciation_inst, context=context):
                        depreciation_lin_obj.write(cr, uid, [depreciation.id], {'move_id': False, 'state':'draft'}, context=context)
                        if depreciation.asset_module_id:
                            for account_asset in depreciation.asset_module_id.account_asset_asset_ids:
                                account_asset_line = self.search(cr, uid, [('asset_id', '=', account_asset.id), ('depreciation_date','=',account_asset_line.depreciation_date)])
                                if account_asset_line:
                                    self.write(cr, uid, account_asset_line[0], {'move_id': False,'state':'draft'}, context=context)

                if _account_move.df_asset_move_id.id:
                    asset_move_inst = asset_move_obj.browse(cr, uid, [_account_move.df_asset_move_id.id],
                                                            context=context)
                    if asset_move_inst:
                        if len(asset_move_inst[0].account_move_ids) == 1:
                            asset_move_obj.draft(cr, uid, [_account_move.df_asset_move_id.id], context=context)
                        else:
                            contacm = 0
                            for acm in asset_move_inst[0].account_move_ids:
                                if acm.id in ids:
                                    contacm += 1
                            if contacm == 2:
                                asset_move_obj.draft(cr, uid, [_account_move.df_asset_move_id.id], context=context)
                            # else:
                            #     raise osv.except_osv(_('Error !'), _(
                            #         'You can not remove account move because its associated to other account move asset.'))

        return super(account_move, self).unlink(cr, uid, ids, context=context)


account_move()

class account_move_line(osv.osv):
    """
    Class purpose:
        - Desoft solution to validate input accounting entries according to their\
          nature

    Type of inheritances used:
        - Class Inheritance.

    Inheritance Purpose:
        - Used to extend the functionalities of the Move Line of OpenERP.

    Inherited model:
        - account.move.line

    Model Fields:
        - asset_module_id: { type: (many2one), help: (Asset Module) }

    """
    _inherit = 'account.move.line'
    _columns = {
        'asset_module_id': fields.many2one('df.asset.module', 'Asset Module'),

    }
account_move_line

class df_asset_move(osv.osv):
    """
    Class purpose:
        - Desoft solution to save all information related to the movement of assets

    Model Fields:
        - company: { type: (char), help: (Entity) }
        - company_code: { type: (char), help: (Company code) }
        - address: { type: (text), help: (Address) }
        - asset_move_category_id: { type: (many2one), help: (Operation type),}
        - asset_move_category_code: { type: (char), help: (Operation code) }
        - account_asset_asset_id: { type: (many2one), help: (Asset) }
        - description: { type: (text), help: (Description asset) }
        - date: { type: (date), help: (Operation date) }
        - depreciation_date: { type: (date), help: (Depreciation date) }
        - accumulated_depreciation_amount: { type: (float), help: (Depreciation amount) }
        - sale_amount: { type: (float), help: (Sale price) }
        - valuation_amount: { type: (float), help: (Valuation amount) }
        - asset_move_resource: { type: (many2one), help: (Resource) }
        - receiver_name: { type: (many2one), help: (Receptor name) }
        - reception_date: { type: (date), help: (Date of reception) }
        - technical_id: { type: (many2one), help: (Technician) }
        - technical_charge: { type: (char), help: (Charge of Technician) }
        - area: { type: (char), help: (Area of responsibility) }
        - reception_area: { type: (many2one), help: (Area receptora) }
        - tec_state: { type: (many2one), help: (State technical asset) }
        - who_elaborate_model: { type: (char), help: (Elaborated by) }
        - who_approve_model: { type: (many2one), help: (Approved by) }
        - who_approve_model_charge: { type: (char), help: (Charge of to who it approves) }
        - authorization_date: { type: (date), help: (Authorization date) }
        - who_score_registration: { type: (many2one), help: (Entered by) }
        - emission_date: { type: (date), help: (Emission date) }
        - emission_number: { type: (char), help: (Number of model) }
        - proof_number: { type: (integer), help: (Number of the voucher) }
        - proof_date: { type: (date), help: (Dates of the voucher) }
        - move_description: { type: (text), help: (Description of the movement) }
        - state:  { type: (selection), help: (State), values: (Draft, Approved, Confirmed, Canceled) }
        - account_move_ids: { type: (one2many), help: (Account move entry) }
        - move_group_type: { type: (selection), help: (Move Group Type) }
        - company_id: { type: (many2one), help: (Company to receive the asset) }
        - predecessor_move_id: { type: (many2one), help: (Predecessor) }
        - revert_move: { type: (boolean), help: (Revert) }
        - last_account_move: { type: (many2one), help: (Last account move) }
        - module_move: { type: (boolean), help: (Module move) }
        - asset_module_id: { type: (many2one), help: (Asset module) }
        - is_linking_module: { type: (boolean), help: (Is created by Link the Asset to Module) }
        - partner_id: { type: (many2one), help: (Partner) }
        - move_category_domain: { type: (function)}
        - move_confirmed: { type: (function)}

    Restrictions:
        - _check_valuation_amount: (This function checks that the value of avaluo is not equal to 0)
        - _check_valuation_amount: (This function checks if a movement is high by restructuration \
                                    the accumulated depreciation is not less than the value of assets)
        - _check_accumulated_depreciation_zero: (This function checks if a movement is high by restructuration \
                                                the accumulated depreciation is not less or equal to 0)

    Related Views:
        - view_asset_move_form: {type : (form) }

        - view_asset_move_tree: {type : (tree) }

        - view_asset_move_search: {type : (search)}


    """
    _name = "df.asset.move"
    _description = "Asset Move"
    _rec_name = 'emission_number'

    def _get_default_depreciation_date(self, cr, uid, context=None):
        if datetime.now().month == 12:
            return datetime(datetime.now().year + 1,01, 01).strftime('%d/%m/%Y')
        else:
            return datetime(datetime.now().year,datetime.now().month + 1, 01).strftime('%d/%m/%Y'),

    def get_move_confirmed(self, cr, uid, ids, name, args, context=None):
        res = {}
        for line in self.browse(cr, uid, ids, context=context):
            res[line.id] = False
            if line.state == 'confirmed' and line.asset_move_category_code in ('01','03','04','05','06','07','09','11','12','13','16','17','18','19','20','28','29'):
                res[line.id] = True
        return res

    def _set_move_category_domain(self, cr, uid, id, name, value, arg, context=None):
        return True

    def _get_move_category_domain(self, cr, uid, ids, field_name=None, args=None, context=None):
        res = {}
        #moves = self.browse(cr, uid, ids[0], context=context)
        for moves in self.browse(cr, uid, ids, context):
            res[moves.id] = moves.asset_move_category_id.id
        return res
    #
    # def _default_move_category_domain(self, cr, uid, context):
    #     move_ids = self.pool.get('df.asset.move.category').search(cr, uid, [])
    #     return str(move_ids)

    _columns = {
        'company': fields.char('Entity', size=255, readonly=True),
        'company_code': fields.char('Company code', size=255, readonly=True),
        'address': fields.text('Address', readonly=True),
        'asset_move_category_id': fields.many2one('df.asset.move.category', "Operation type", required=True, domain="[('code', 'not in',('24','26','28','29')),('id','in',move_category_domain)]", states={'confirmed': [('readonly', True)], 'canceled': [('readonly', True)]}),

        'asset_move_category_code': fields.char("Operation code", size=20),
        'account_asset_asset_id': fields.many2one('account.asset.asset', "Asset",
                                                  domain="[('state', '!=', 'close')]", states={'confirmed': [('readonly', True)], 'canceled': [('readonly', True)]},help='Asset'),
        'description': fields.text('Description asset', readonly=True, states={'confirmed': [('readonly', True)], 'canceled': [('readonly', True)]}),
        'date': fields.date("Date operation", required=True, states={'confirmed': [('readonly', True)], 'canceled': [('readonly', True)]}, help='Operation date'),
        'depreciation_date': fields.date("Depreciation date", states={'confirmed': [('readonly', True)], 'canceled': [('readonly', True)]}),
        'accumulated_depreciation_amount': fields.float("Depreciation amount", states={'confirmed': [('readonly', True)], 'canceled': [('readonly', True)]}),
        'sale_amount': fields.float("Sale price", states={'confirmed': [('readonly', True)], 'canceled': [('readonly', True)]}),
        'valuation_amount': fields.float("Valuation amount", states={'confirmed': [('readonly', True)], 'canceled': [('readonly', True)]}),
        'asset_move_resource': fields.many2one('df.resource', "Resource", states={'confirmed': [('readonly', True)], 'canceled': [('readonly', True)]}),
        'receiver_name': fields.many2one('hr.employee', 'Receptor name', states={'confirmed': [('readonly', True)], 'canceled': [('readonly', True)]}),
        'reception_date': fields.date("Date of reception", states={'confirmed': [('readonly', True)], 'canceled': [('readonly', True)]}),
        'technical_id': fields.many2one('hr.employee', 'Technician', states={'confirmed': [('readonly', True)], 'canceled': [('readonly', True)]}),
        'technical_charge': fields.char('Charge of Technician', size=255, states={'confirmed': [('readonly', True)], 'canceled': [('readonly', True)]}),
        'area': fields.char('Area of responsibility', size=255, readonly=True, states={'confirmed': [('readonly', True)], 'canceled': [('readonly', True)]}),
        'reception_area': fields.many2one('df.resp.area', 'Area receptora', states={'confirmed': [('readonly', True)], 'canceled': [('readonly', True)]}),
        'tec_state': fields.many2one('df.technical.state', 'State technical asset', states={'confirmed': [('readonly', True)], 'canceled': [('readonly', True)]}),
        'who_elaborate_model': fields.char('Elaborated by', size=255, readonly=True, states={'confirmed': [('readonly', True)], 'canceled': [('readonly', True)]}),
        'who_approve_model': fields.many2one('hr.employee', 'Approved by', states={'confirmed': [('readonly', True)], 'canceled': [('readonly', True)]}),
        'who_approve_model_charge': fields.char('Charge of to who it approves', size=255, states={'confirmed': [('readonly', True)], 'canceled': [('readonly', True)]}),
        'authorization_date': fields.date("Authorization date", states={'confirmed': [('readonly', True)], 'canceled': [('readonly', True)]}),
        'who_score_registration': fields.many2one('hr.employee', 'Entered by', states={'confirmed': [('readonly', True)], 'canceled': [('readonly', True)]}),
        'emission_date': fields.date("Date broadcast", required=True, states={'confirmed': [('readonly', True)], 'canceled': [('readonly', True)], 'approved': [('readonly', True)]}, help='Emission date'),
        'emission_number': fields.char("Number of model", size=255, states={'confirmed': [('readonly', True)], 'canceled': [('readonly', True)]}),
        'proof_number': fields.integer("Number of the voucher", states={'confirmed': [('readonly', True)], 'canceled': [('readonly', True)]}),
        'proof_date': fields.date("Dates of the voucher", states={'confirmed': [('readonly', True)], 'canceled': [('readonly', True)]}),
        'move_description': fields.text('Note', required=True, states={'confirmed': [('readonly', True)], 'canceled': [('readonly', True)]}, help='Description of the movement'),
        'state': fields.selection([('draft', 'Draft'), ('approved', 'Approved'), ('confirmed', 'Confirmed'), ('canceled', 'Canceled')], 'State',
                                  required=True, states={'confirmed': [('readonly', True)], 'canceled': [('readonly', True)]}),
        'account_move_ids': fields.one2many('account.move', 'df_asset_move_id', 'Account move entry', states={'confirmed': [('readonly', True)], 'canceled': [('readonly', True)]}),
        'move_group_type': fields.selection([('alta', 'Alta'), ('baja', 'Baja'), ('ninguno', 'Ninguno')],
                                                 'Move Group Type', states={'confirmed': [('readonly', True)], 'canceled': [('readonly', True)]}),
        'company_id': fields.many2one('res.company', 'Company', help="Company to receive the asset.", states={'confirmed': [('readonly', True)], 'canceled': [('readonly', True)]}),
        'predecessor_move_id': fields.many2one('df.asset.move', 'Predecessor'),
        'revert_move': fields.boolean('Revert'),
        'last_account_move': fields.many2one('account.move', 'Last account move'),
        'module_move': fields.boolean('Move of modules',states={'confirmed': [('readonly', True)], 'canceled': [('readonly', True)]},help='Module move'),
        'asset_module_id': fields.many2one('df.asset.module', 'Asset module',states={'confirmed': [('readonly', True)], 'canceled': [('readonly', True)]}, help='Asset module'),
        'is_linking_module':fields.boolean('Is created by Link the Asset to Module'),
        'partner_id': fields.many2one('res.partner', 'Partner',
                                      states={'confirmed': [('readonly', True)], 'canceled': [('readonly', True)]}),
        'move_category_domain': fields.function(_get_move_category_domain, fnct_inv=_set_move_category_domain, type='text',method=True, store=False),
        'move_confirmed': fields.function(get_move_confirmed, type='boolean', method=True, store=False),
        'employee_technical': fields.boolean(string='Employee',help="Check this option if the employee is the entity."),
        'technical_external': fields.char('External Technical', size=255)

    }

    def _check_accumulated_depreciation(self, cr, uid, ids, context=None):
        move_obj = self.browse(cr, uid, ids[0], context)
        if move_obj.asset_move_category_code == '19' or move_obj.asset_move_category_code == '11':
            if move_obj.accumulated_depreciation_amount >= 0:
                if move_obj.accumulated_depreciation_amount > move_obj.account_asset_asset_id.purchase_value:
                    return False
                else:
                    return True
        return True

    def _check_accumulated_depreciation_zero(self, cr, uid, ids, context=None):
        move_obj = self.browse(cr, uid, ids[0], context)
        if move_obj.asset_move_category_code == '19' or move_obj.asset_move_category_code == '11':
            if move_obj.accumulated_depreciation_amount <= 0:#move_obj.asset_move_category_code == '20'
                return False
            else:
                return True
        return True

    def _check_sale_amount(self, cr, uid, ids, context=None):

        move_obj = self.browse(cr, uid, ids[0], context)

        if move_obj.sale_amount != 0 and move_obj.asset_move_category_code == '07':
            if move_obj.sale_amount > move_obj.account_asset_asset_id.purchase_value:
                return False
            else:
                return True
        return True

    def _check_sale_amount_zero(self, cr, uid, ids, context=None):

        move_obj = self.browse(cr, uid, ids[0], context)

        if move_obj.sale_amount <= 0 and move_obj.asset_move_category_code == '07':
            return False
        else:
            return True
        return True

    def _check_valuation_amount(self, cr, uid, ids, context=None):

        move_obj = self.browse(cr, uid, ids[0], context)
        if move_obj.valuation_amount <= 0 and move_obj.asset_move_category_code == '13':
            return False
        return True

    def _check_area_resp(self, cr, uid, ids, context=None):

        move_obj = self.browse(cr, uid, ids[0], context)

        if move_obj.asset_move_category_code in ('10', '11', '12', '21', '22', '23'):
            if move_obj.area == move_obj.reception_area.name:
                return False
            else:
                return True
        return True

    def _check_reception_date(self, cr, uid, ids, context=None):

        move_obj = self.browse(cr, uid, ids[0], context)
        if move_obj.asset_move_category_id.code in('01', '10', '11', '12', '19', '21', '22', '26', '24', '23'):
            if move_obj.reception_date < move_obj.emission_date:
                return False
        return True

    def _check_emission_date(self, cr, uid, ids, context=None):

        move_obj = self.browse(cr, uid, ids[0], context)
        actual_date = datetime.now().strftime('%Y-%m-%d')

        if move_obj.emission_date < actual_date and move_obj.state =='draft':
            return False
        return True

    def _check_date(self, cr, uid, ids, context=None):

        move_obj = self.browse(cr, uid, ids[0], context)

        if move_obj.date < move_obj.emission_date:
            return False
        return True

    def _check_authorization_date(self, cr, uid, ids, context=None):

        move_obj = self.browse(cr, uid, ids[0], context)

        if move_obj.authorization_date < move_obj.emission_date:
            return False
        return True

    def _check_depreciation_date(self, cr, uid, ids, context=None):

        move_obj = self.browse(cr, uid, ids[0], context)
        if move_obj.asset_move_category_id.code in('01','03','04','05','06','19'):
            if move_obj.depreciation_date < move_obj.emission_date:
                return False
        return True

    _constraints = [
        #(_check_sale_amount, "The sale amount can not be major than purchase_value of asset!", ['sale_amount']),
        (_check_valuation_amount, "The valuation amount can not be 0!", ['valuation_amount']),
        (_check_accumulated_depreciation,
         "The accumulated depreciation amount can not be major than purchase_value of asset!",
         ['accumulated_depreciation_amount']),
        (_check_accumulated_depreciation_zero, "The accumulated depreciation amount can not be 0!",
         ['accumulated_depreciation_amount']),
        #(_check_sale_amount_zero, "The sale amount can not be 0!", ['valuation_amount']),
    ]

    def period_close(self, cr, uid, ids, context=None):
        period_obj = self.pool.get('account.period')
        asset_move = self.browse(cr, uid, ids, context=context)
        asset_move = asset_move[0]
        now_date = time.strftime('%Y-%m-%d')
        period_ids = period_obj.find(cr, uid, asset_move.date, context=context)
        period_objs = period_obj.browse(cr, uid, period_ids, context)

        if period_objs:
            period_objs = period_objs[0]
            if period_objs.state == 'draft':
                return True
            else:
                return False

        return False

    def validate_create_move_rules(self, cr, uid, ids, context=None):
        if not self.period_close(cr, uid, ids, context=context):
            raise osv.except_osv(_('Warning !'),
                                 _('You can not create asset move in period close.'))
            # move = []
        # move = self.browse(cr, uid, ids, context=context)
        #
        # if move:
        #     asset_id = move[0].account_asset_asset_id.id
        #
        #     if self._validate_others_move_in(cr, uid, asset_id, move[0].move_agrupation_type):
        #         raise osv.except_osv(_('Warning !'), _('You can not confirm move because this asset have an confirmed entry move.'))
        #     return True
        return True

    def _check_moves(self, cr, uid, ids, method, context=None):
        account_move_obj = self.pool.get('account.move')
        asset_obj = self.pool.get('account.asset.asset')
        #if account_move_obj.move_id:
        for move_obj in self.browse(cr, uid, ids, context=context):
            if move_obj.state == 'confirmed':
                raise osv.except_osv(_('Error !'),
                                     _('You can not remove an asset move in confirmed state.'))
            if move_obj.account_asset_asset_id.product_id and move_obj.asset_move_category_id.groups == 'alta':
                raise osv.except_osv(_('Error !'),
                                     _('You can not delete a movement of an active high that comes from stock and must cancel..'))
            if move_obj.account_move_ids:
                for move in move_obj.account_move_ids:
                    if account_move_obj.browse(cr, uid, [move]):
                        if method == 'write':
                            raise osv.except_osv(_('Error !'),
                                                 _(
                                                     'You can not desactivate an asset move that contains some journal items.'))
                        elif method == 'unlink':
                            raise osv.except_osv(_('Error !'),
                                                 _('You can not remove an asset move containing journal items.'))
            pre_id = self.search(cr, uid, [('predecessor_move_id', '=', move_obj.id)])
            if pre_id:
                self.write(cr, uid, [pre_id[0]], {'predecessor_move_id': False, 'revert_move': True}, context)
            if move_obj.state == 'draft' or move_obj.state == 'approved':
                if move_obj.asset_move_category_id.groups == 'alta':
                    context.update({'asset_move': True})
                    asset_id = move_obj.account_asset_asset_id.id
                    asset_obj.unlink(cr, uid, [asset_id], context=context)




        return True

    def unlink(self, cr, uid, ids, context=None):
        self._check_moves(cr, uid, ids, "unlink", context=context)
        return super(df_asset_move, self).unlink(cr, uid, ids, context=context)

    def _validate_others_move_in(self, cr, uid, asset_id, move_type):

        move = self.search(cr, uid, [('account_asset_asset_id', '=', asset_id), ('state', '=', 'confirmed'),
                                     ('move_agrupation_type', '=', move_type),
                                     ('move_agrupation_type', '<>', 'ninguno')])
        if move:
            return True
        return False

    def create(self, cr, uid, vals, context=None):

        vals['state'] = 'draft'
        if not vals['asset_move_category_id'] or vals['asset_move_category_id'] == '-1':
            raise osv.except_osv(_('Warning !'), _('Please choose a type of operation.'))

        asset_obj = self.pool.get('account.asset.asset')
        date = time.strftime('%Y-%m-%d')

        if vals.has_key('emission_date') and vals['emission_date'] < date:
            raise osv.except_osv(_('Warning !'), _('The emission date can not be less than the current date.'))
        if vals.has_key('depreciation_date') and vals['depreciation_date'] < date:
            raise osv.except_osv(_('Warning !'), _('The depreciation start date can not be less than the current date.'))
        if vals.has_key('authorization_date') and vals['authorization_date'] < date:
            raise osv.except_osv(_('Warning !'), _('The authorization date can not be less than the current date.'))
        if vals['date'] < date:
            raise osv.except_osv(_('Warning !'), _('The operation date can not be less than the current date.'))

        if vals['account_asset_asset_id']:
            rec = asset_obj.read(cr, uid, [vals['account_asset_asset_id']])
            if rec:
                vals['description'] = rec[0]['note']
                asset_company_id = self.pool.get('res.company')
                calle = ''
                numero = ''
                entre_calle1 = ''
                entre_calle2 = ''
                provincia = ''
                municipio = ''
                pais = ''

                company_code = asset_company_id.browse(cr, uid, rec[0]['company_id'][0], context=context)
                vals['company'] = company_code.name
                vals['company_code'] = company_code.code

                if company_code.street != False:
                    calle = str(company_code.street)
                if company_code.number != False:
                    numero = str(', #') + str(company_code.number)
                if company_code.street2 != False:
                    entre_calle1 = str(', entre ') + str(company_code.street2)
                if company_code.street3 != False:
                    entre_calle2 = str(' y ') + str(company_code.street3)
                if company_code.municipality_id.id != False and company_code.street != False:
                    municipio = str(', ') + str(company_code.municipality_id.name) + str(', ')
                elif company_code.municipality_id.id != False and company_code.street == False:
                    municipio = str(company_code.municipality_id.name) + str(', ')
                if company_code.state_id.id != False:
                    provincia = str(company_code.state_id.name) + str(', ')
                if company_code.country_id.id != False:
                    pais = str(company_code.country_id.name)

                vals['address'] = calle + numero + entre_calle1 + entre_calle2 + municipio + provincia + pais
                asset_area = self.pool.get('df.resp.area')
                if rec[0]['area']:
                    areaname = asset_area.read(cr, uid, [rec[0]['area'][0]])
                    vals['area'] = areaname[0]['name']

        if vals.get('technical_id', False):
            employee_obj = self.pool.get('hr.employee')

            rec = employee_obj.browse(cr, uid, [vals['technical_id']])
            if rec:
                vals['technical_charge'] = rec[0].job_id.position_id.name

        if vals.get('who_approve_model', False):
            employee_obj = self.pool.get('hr.employee')

            rec = employee_obj.browse(cr, uid, [vals['who_approve_model']])
            if rec:
                vals['who_approve_model_charge'] = rec[0].job_id.position_id.name

        move_id = super(df_asset_move, self).create(cr, uid, vals, context)
        if vals.get('account_asset_asset_id', False):
            asset_id = vals['account_asset_asset_id']
            move_ids = self.search(cr, uid, [('account_asset_asset_id', '=', asset_id),('id','!=', move_id),('predecessor_move_id','=', False)])
        elif vals.get('asset_module_id', False):
            asset_module_id = vals['asset_module_id']
            move_ids = self.search(cr, uid, [('asset_module_id', '=', asset_module_id),('id','!=', move_id),('predecessor_move_id','=', False)])

        if move_ids:
            self.write(cr, uid, [move_ids[0]], {'predecessor_move_id': move_id}, context=context)
        return move_id

    def write(self, cr, uid, ids, vals, context=None):
        asset_obj = self.pool.get('account.asset.asset')
        if isinstance(ids, (int, long)):
            move = self.browse(cr, uid, [ids], context=context)
        else:
            move = self.browse(cr, uid, ids, context=context)
        if vals.get('asset_move_category_id', False):
            if not vals['asset_move_category_id'] or vals['asset_move_category_id'] == '-1':
                raise osv.except_osv(_('Warning !'), _('Please choose a type of operation.'))
        rec = {}
        if vals.has_key('emission_date') and vals['emission_date'] < move[0].emission_date:
            raise osv.except_osv(_('Warning !'), _('The emission date can not be less than the earlier date.'))
        if vals.has_key('depreciation_date') and vals['depreciation_date'] < move[0].depreciation_date:
            raise osv.except_osv(_('Warning !'), _('The depreciation start date can not be less than the earlier date.'))
        if vals.has_key('authorization_date') and vals['authorization_date'] < move[0].authorization_date:
            raise osv.except_osv(_('Warning !'), _('The authorization date can not be less than the earlier date.'))
        if vals.has_key('date') and vals['date'] < move[0].date:
            raise osv.except_osv(_('Warning !'), _('The operation date can not be less than the earlier date.'))

        if vals.get('account_asset_asset_id', False):
            rec = asset_obj.read(cr, uid, [vals['account_asset_asset_id']])
        if rec:
            vals['description'] = rec[0]['note']
            asset_company_id = self.pool.get('res.company')
            # 0
            calle = ''
            numero = ''
            entre_calle1 = ''
            entre_calle2 = ''
            provincia = ''
            municipio = ''
            pais = ''
            company_code = asset_company_id.browse(cr, uid, rec[0]['company_id'][0], context=context)
            vals['company'] = company_code.name
            vals['company_code'] = company_code.code

            if company_code.street != False:
                calle = str(company_code.street)
            if company_code.number != False:
                numero = str(', #') + str(company_code.number)
            if company_code.street2 != False:
                entre_calle1 = str(', entre ') + str(company_code.street2)
            if company_code.street3 != False:
                entre_calle2 = str(' y ') + str(company_code.street3)
            if company_code.municipality_id.id != False and company_code.street != False:
                municipio = str(', ') + str(company_code.municipality_id.name) + str(', ')
            elif company_code.municipality_id.id != False and company_code.street == False:
                municipio = str(company_code.municipality_id.name) + str(', ')
            if company_code.state_id.id != False:
                provincia = str(company_code.state_id.name) + str(', ')
            if company_code.country_id.id != False:
                pais = str(company_code.country_id.name)

            vals['address'] = calle + numero + entre_calle1 + entre_calle2 + municipio + provincia + pais
            asset_area = self.pool.get('df.resp.area')
            if rec[0]['area']:
                areaname = asset_area.read(cr, uid, [rec[0]['area'][0]])
                vals['area'] = areaname[0]['name']

        if vals.get('technical_id', False):
            employee_obj = self.pool.get('hr.employee')

            rec = employee_obj.browse(cr, uid, [vals['technical_id']])
            if rec:
                vals['technical_charge'] = rec[0].job_id.position_id.name

        if vals.get('who_approve_model', False):
            employee_obj = self.pool.get('hr.employee')

            rec = employee_obj.browse(cr, uid, [vals['who_approve_model']])
            if rec:
                vals['who_approve_model_charge']  = rec[0].job_id.position_id.name

        pred_state = vals.get('state', False)
        code = vals.get('asset_move_category_code', False)
        move_ids = self.search(cr, uid, [('id','!=', ids),('predecessor_move_id','=', ids)])
        # var = True
        if vals.has_key('revert_move'):
            return super(df_asset_move, self).write(cr, uid, ids, vals, context=context)
        else:
            if move_ids:
                if pred_state:
                    if pred_state == 'confirmed':
                        self.write(cr, uid, [move_ids[0]], {'revert_move': False}, context=context)
                        vals['revert_move']= True
        return super(df_asset_move, self).write(cr, uid, ids, vals, context=context)

    def pre_predecessor(self, cr, uid, id, context=None):
        p_id = self.search(cr, uid, [('predecessor_move_id', '=', id), ('id', '!=', id)])
        if p_id:
            if self.browse(cr, uid, p_id[0], context=context).asset_move_category_code == '13':
                p_id = self.pre_predecessor(p_id[0])
        return p_id

    def operation_sale(self, cr, uid, ids, context=None):
        can_close = False
        if context is None:
            context = {}
        asset_obj = self.pool.get('account.asset.asset')
        period_obj = self.pool.get('account.period')
        depreciation_lin_obj = self.pool.get('account.asset.depreciation.line')
        move_obj = self.pool.get('account.move')
        move_line_obj = self.pool.get('account.move.line')
        currency_obj = self.pool.get('res.currency')
        created_move_ids = []
        asset_id = ''
        for move in self.browse(cr, uid, ids, context=context):
            # if currency_obj.is_zero(cr, uid, move.account_asset_asset_id.currency_id, move.remaining_value):
            #     can_close = True
            operation_date = move.date#time.strftime(
            #'%Y-%m-%d')#move.account_asset_asset_id.prorata and move.account_asset_asset_id.purchase_date or
            period_ids = period_obj.find(cr, uid, operation_date, context=context)
            period_object = period_obj.browse(cr, uid, period_ids, context=context)
            period_dep_ids = period_obj.find(cr, uid, move.depreciation_date, context=context)
            company_currency = move.account_asset_asset_id.company_id.currency_id.id
            current_currency = move.account_asset_asset_id.currency_id.id
            context.update({'date': operation_date})

            period_objs = period_obj.browse(cr, uid, period_dep_ids, context)

            depreciation_line_ids = depreciation_lin_obj.search(cr, uid,
                                                                [('state', '=', 'ready'),
                                                                 ('asset_id', '=', move.account_asset_asset_id.id)])
            if depreciation_line_ids:
                raise osv.except_osv(_('Warning!'), _('You have depreciations without posting.'))


            depreciation_line_ids = depreciation_lin_obj.search(cr, uid,
                                                                [('depreciation_date', '=', period_objs[0].date_start),
                                                                 ('asset_id', '=', move.account_asset_asset_id.id)])
            depreciation_objs = depreciation_lin_obj.browse(cr, uid, depreciation_line_ids, context)

            if not depreciation_objs:
                raise osv.except_osv(_('Warning !'), _('You do not have depreciation in the period.'))

            if not move.account_asset_asset_id.category_id.account_depreciation_id.id:
                raise osv.except_osv(_('Warning !'), _('You do not have the depreciation account configured.'))

            if not move.account_asset_asset_id.category_id.account_asset_id.id:
                raise osv.except_osv(_('Warning !'), _('You do not have the asset account configured.'))

            if not move.account_asset_asset_id.category_id.account_inversiones_id.id:
                raise osv.except_osv(_('Warning !'), _('You do not have the investment account configured.'))

            remaining_value = depreciation_objs[0].remaining_value

            amount = move.account_asset_asset_id.purchase_value
            value_residual = move.account_asset_asset_id.value_residual
            # if amount == value_residual:
            #     raise osv.except_osv(_('Warning !'), _('El activo tiene que haber depreciado.'))
            if not move.account_asset_asset_id.category_id.journal_id:
                raise osv.except_osv(_('Warning !'), _('You can not confirm a move without having configured the journal of assets.'))
            sign = move.account_asset_asset_id.category_id.journal_id.type = 'purchase' and 1 or -1
            asset_name = move.account_asset_asset_id.name
            reference = move.emission_number#move.name
            asset_id = move.account_asset_asset_id.id
            move_vals = {
                'name': asset_name,
                'date': operation_date,
                'ref': reference,
                'narration': move.move_description + ' : ' + asset_name,
                'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                'journal_id': move.account_asset_asset_id.category_id.journal_id.id,
                'df_asset_move_id': move.id,
                'module': 'df_asset',
            }
            move_id = move_obj.create(cr, uid, move_vals, context=context)
            #journal_id = move.account_asset_asset_id.category_id.journal_id.id
            journal_id = move.account_asset_asset_id.category_id.journal_id.id
            partner_id = move.account_asset_asset_id.partner_id.id
            move_line_obj.create(cr, uid, {
                'name': asset_name,
                'ref': reference,
                'move_id': move_id,
                'account_id': move.account_asset_asset_id.category_id.account_asset_id.id,
                'debit': 0.0,
                'credit': amount,
                'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                'journal_id': journal_id,
                'partner_id': partner_id,
                'currency_id': company_currency <> current_currency and current_currency or False,
                'amount_currency': company_currency <> current_currency and - sign * 100 or 0.0,
                'date': operation_date,
                #'analytic_account_id': move.account_asset_asset_id.category_id.account_analytic_id.id
                #'asset_id': move.account_asset_asset_id.id
            },context=context)
            if amount != value_residual:
                move_line_obj.create(cr, uid, {
                    'name': asset_name,
                    'ref': reference,
                    'move_id': move_id,
                    'account_id': move.account_asset_asset_id.category_id.account_depreciation_id.id,
                    'credit': 0.0,
                    'debit': amount - value_residual,
                    'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                    'journal_id': journal_id,
                    'partner_id': partner_id,
                    'currency_id': company_currency <> current_currency and current_currency or False,
                    'amount_currency': company_currency <> current_currency and sign * 100 or 0.0,
                    #'analytic_account_id': move.asset_move_category_id.property_account_asset.id,
                    'date': operation_date
                    #'asset_id': move.account_asset_asset_id.id
                },context=context)
            move_line_obj.create(cr, uid, {
                'name': asset_name,
                'ref': reference,
                'move_id': move_id,
                'account_id': move.account_asset_asset_id.category_id.account_inversiones_id.id,
                'credit': 0.0,
                'debit': value_residual,
                'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                'journal_id': journal_id,
                'partner_id': partner_id,
                'currency_id': company_currency <> current_currency and current_currency or False,
                'amount_currency': company_currency <> current_currency and sign * 100 or 0.0,
                #'analytic_account_id': move.asset_move_category_id.property_account_asset.id,
                'date': operation_date
                #'asset_id': move.account_asset_asset_id.id
            },context=context)

            depreciation_line_ids_del = depreciation_lin_obj.search(cr, uid, [
                ('depreciation_date', '>', period_objs[0].date_start), ('asset_id', '=', asset_id)])
            if depreciation_line_ids_del:
                depreciation_lin_obj.unlink(cr, uid, depreciation_line_ids_del)
            can_close = True

            #self.write(cr, uid, move.id, {'move_id': move_id}, context=context)
            created_move_ids.append(move_id)
            move_obj.button_validate(cr, uid, [move_id], context)
            if can_close:
                asset_obj.move_close(cr, uid, [move.account_asset_asset_id.id], context=context)
        return created_move_ids

    def operation_purchase(self, cr, uid, ids, context=None):
        can_close = False
        if context is None:
            context = {}
        asset_obj = self.pool.get('account.asset.asset')
        period_obj = self.pool.get('account.period')
        move_obj = self.pool.get('account.move')
        move_line_obj = self.pool.get('account.move.line')
        currency_obj = self.pool.get('res.currency')
        created_move_ids = []

        for move in self.browse(cr, uid, ids, context=context):
            # if currency_obj.is_zero(cr, uid, move.account_asset_asset_id.currency_id, move.remaining_value):
            #     can_close = True
            operation_date = move.date#time.strftime('%Y-%m-%d')
            period_ids = period_obj.find(cr, uid, operation_date, context=context)
            period_object = period_obj.browse(cr, uid, period_ids, context=context)
            company_currency = move.account_asset_asset_id.company_id.currency_id.id
            current_currency = move.account_asset_asset_id.currency_id.id
            context.update({'date': operation_date})
            if not move.account_asset_asset_id.category_id.account_asset_id.id:
                raise osv.except_osv(_('Warning !'), _('You do not have the asset account configured.'))
            if not move.account_asset_asset_id.category_id.account_purchase_id.id:
                raise osv.except_osv(_('Warning !'), _('You do not have the account purchase configured.'))

            amount = move.account_asset_asset_id.purchase_value
            if not move.account_asset_asset_id.category_id.journal_id:
                raise osv.except_osv(_('Warning !'), _('You can not confirm a move without having configured the journal of assets.'))
            sign = move.account_asset_asset_id.category_id.journal_id.type = 'purchase' and 1 or -1
            asset_name = move.account_asset_asset_id.name
            reference = move.emission_number
            move_vals = {
                'name': asset_name,
                'date': operation_date,
                'ref': reference,
                'narration': move.move_description + ' : ' + asset_name,
                'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                'journal_id': move.account_asset_asset_id.category_id.journal_id.id,
                'df_asset_move_id': move.id,
                'module': 'df_asset'
            }
            move_id = move_obj.create(cr, uid, move_vals, context=context)
            journal_id = move.account_asset_asset_id.category_id.journal_id.id
            partner_id = move.account_asset_asset_id.partner_id.id
            move_line_obj.create(cr, uid, {
                'name': asset_name,
                'ref': reference,
                'move_id': move_id,
                'account_id': move.account_asset_asset_id.category_id.account_purchase_id.id,
                'debit': 0.0,
                'credit': amount,
                'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                'journal_id': journal_id,
                'partner_id': partner_id,
                'currency_id': company_currency <> current_currency and current_currency or False,
                'amount_currency': company_currency <> current_currency and - sign * 100 or 0.0,
                'date': operation_date
                #'asset_id': move.account_asset_asset_id.id
            },context=context)
            move_line_obj.create(cr, uid, {
                'name': asset_name,
                'ref': reference,
                'move_id': move_id,
                'account_id': move.account_asset_asset_id.category_id.account_asset_id.id,
                'credit': 0.0,
                'debit': amount,
                'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                'journal_id': journal_id,
                'partner_id': partner_id,
                'currency_id': company_currency <> current_currency and current_currency or False,
                'amount_currency': company_currency <> current_currency and sign * 100 or 0.0,
                #'analytic_account_id': move.asset_move_category_id.property_account_asset.id,
                'date': operation_date,
                #'analytic_account_id': move.account_asset_asset_id.category_id.account_analytic_id.id
                #'asset_id': move.account_asset_asset_id.id
            },context=context)
            #self.write(cr, uid, move.id, {'move_id': move_id}, context=context)
            created_move_ids.append(move_id)
            asset_obj.write(cr, uid, [move.account_asset_asset_id.id],
                            {'old_purchase_date': move.account_asset_asset_id.purchase_date}, context=context)
            self.write(cr, uid, move.id, {'last_account_move':move_id}, context=context)
            move_obj.button_validate(cr, uid, [move_id], context)
            # if can_close:
            #     asset_obj.write(cr, uid, [move.account_asset_asset_id.id],
            #                     {'old_purchase_date': move.account_asset_asset_id.purchase_date}, context=context)
            #     asset_obj.write(cr, uid, [move.account_asset_asset_id.id],
            #                     {'state': 'close', 'purchase_date': operation_date}, context=context)

        return created_move_ids

    def operation_high_link_module(self, cr, uid, ids, context=None):
        can_close = False
        if context is None:
            context = {}
        asset_obj = self.pool.get('account.asset.asset')
        period_obj = self.pool.get('account.period')
        move_obj = self.pool.get('account.move')
        move_line_obj = self.pool.get('account.move.line')
        currency_obj = self.pool.get('res.currency')
        created_move_ids = []

        for move in self.browse(cr, uid, ids, context=context):
            operation_date = move.date#time.strftime('%Y-%m-%d')
            period_ids = period_obj.find(cr, uid, operation_date, context=context)
            period_object = period_obj.browse(cr, uid, period_ids, context=context)
            company_currency = move.account_asset_asset_id.company_id.currency_id.id
            current_currency = move.account_asset_asset_id.currency_id.id
            context.update({'date': operation_date})
            if not move.account_asset_asset_id.category_id.account_asset_id.id:
                raise osv.except_osv(_('Warning !'), _('You do not have the asset account configured.'))
            if not move.account_asset_asset_id.category_id.account_transitory_id.id:
                raise osv.except_osv(_('Warning !'), _('You do not have the account transitory configured.'))

            amount = move.account_asset_asset_id.purchase_value
            if not move.account_asset_asset_id.category_id.journal_id:
                raise osv.except_osv(_('Warning !'), _('You can not confirm a move without having configured the journal of assets.'))
            sign = move.account_asset_asset_id.category_id.journal_id.type = 'purchase' and 1 or -1
            asset_name = move.account_asset_asset_id.name
            reference = move.emission_number
            move_vals = {
                'name': asset_name,
                'date': operation_date,
                'ref': reference,
                'narration': move.move_description + ' : ' + asset_name,
                'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                'journal_id': move.account_asset_asset_id.category_id.journal_id.id,
                'df_asset_move_id': move.id,
                'module': 'df_asset'
            }
            move_id = move_obj.create(cr, uid, move_vals, context=context)
            journal_id = move.account_asset_asset_id.category_id.journal_id.id
            partner_id = move.account_asset_asset_id.partner_id.id
            move_line_obj.create(cr, uid, {
                'name': asset_name,
                'ref': reference,
                'move_id': move_id,
                'account_id': move.account_asset_asset_id.category_id.account_transitory_id.id,
                'debit': 0.0,
                'credit': amount,
                'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                'journal_id': journal_id,
                'partner_id': partner_id,
                'currency_id': company_currency <> current_currency and current_currency or False,
                'amount_currency': company_currency <> current_currency and - sign * 100 or 0.0,
                'date': operation_date
                #'asset_id': move.account_asset_asset_id.id
            },context=context)
            move_line_obj.create(cr, uid, {
                'name': asset_name,
                'ref': reference,
                'move_id': move_id,
                'account_id': move.account_asset_asset_id.category_id.account_asset_id.id,
                'credit': 0.0,
                'debit': amount,
                'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                'journal_id': journal_id,
                'partner_id': partner_id,
                'currency_id': company_currency <> current_currency and current_currency or False,
                'amount_currency': company_currency <> current_currency and sign * 100 or 0.0,
                'date': operation_date,
            },context=context)
            created_move_ids.append(move_id)
            self.write(cr, uid, move.id, {'last_account_move':move_id}, context=context)
            move_obj.button_validate(cr, uid, [move_id], context)
            asset_obj.write(cr, uid, [move.account_asset_asset_id.id],
                            {'old_purchase_date': move.account_asset_asset_id.purchase_date}, context=context)

        return created_move_ids

    def operation_high_restructuring(self, cr, uid, ids, context=None):
        can_close = False
        if context is None:
            context = {}
        asset_obj = self.pool.get('account.asset.asset')
        period_obj = self.pool.get('account.period')
        move_obj = self.pool.get('account.move')
        move_line_obj = self.pool.get('account.move.line')
        currency_obj = self.pool.get('res.currency')
        created_move_ids = []
        for move in self.browse(cr, uid, ids, context=context):
            # if currency_obj.is_zero(cr, uid, move.account_asset_asset_id.currency_id, move.remaining_value):
            #     can_close = True
            operation_date = move.date#time.strftime(
            # '%Y-%m-%d')#move.account_asset_asset_id.prorata and move.account_asset_asset_id.purchase_date or
            period_ids = period_obj.find(cr, uid, operation_date, context=context)
            period_object = period_obj.browse(cr, uid, period_ids, context=context)
            company_currency = move.account_asset_asset_id.company_id.currency_id.id
            current_currency = move.account_asset_asset_id.currency_id.id
            context.update({'date': operation_date})

            if not move.account_asset_asset_id.category_id.account_depreciation_id.id:
                raise osv.except_osv(_('Warning !'), _('You do not have the depreciation account configured.'))

            if not move.account_asset_asset_id.category_id.account_asset_id.id:
                raise osv.except_osv(_('Warning !'), _('You do not have the asset account configured.'))

            if not move.account_asset_asset_id.category_id.account_inversiones_id.id:
                raise osv.except_osv(_('Warning !'), _('You do not have the investment account configured.'))

            amount = move.account_asset_asset_id.purchase_value
            depreciation_amount = move.accumulated_depreciation_amount
            if not move.account_asset_asset_id.category_id.journal_id:
                raise osv.except_osv(_('Warning !'), _('You can not confirm a move without having configured the journal of assets.'))
            sign = move.account_asset_asset_id.category_id.journal_id.type = 'purchase' and 1 or -1
            asset_name = move.account_asset_asset_id.name
            reference = move.emission_number
            move_vals = {
                'name': asset_name,
                'date': operation_date,
                'ref': reference,
                'narration': move.move_description + ' : ' + asset_name,
                'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                'journal_id': move.account_asset_asset_id.category_id.journal_id.id,
                'df_asset_move_id': move.id,
                'module': 'df_asset',
            }
            move_id = move_obj.create(cr, uid, move_vals, context=context)
            journal_id = move.account_asset_asset_id.category_id.journal_id.id
            partner_id = move.account_asset_asset_id.partner_id.id
            if depreciation_amount == amount:
                move_line_obj.create(cr, uid, {
                    'name': asset_name,
                    'ref': reference,
                    'move_id': move_id,
                    'account_id': move.account_asset_asset_id.category_id.account_depreciation_id.id,
                    'debit': 0.0,
                    'credit': depreciation_amount,
                    'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                    'journal_id': journal_id,
                    'partner_id': partner_id,
                    'currency_id': company_currency <> current_currency and current_currency or False,
                    'amount_currency': company_currency <> current_currency and - sign * 100 or 0.0,
                    'date': operation_date
                    #'asset_id': move.account_asset_asset_id.id
                }, context=context)
                move_line_obj.create(cr, uid, {
                    'name': asset_name,
                    'ref': reference,
                    'move_id': move_id,
                    'account_id': move.account_asset_asset_id.category_id.account_asset_id.id,
                    'debit': amount,
                    'credit': 0.0,
                    'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                    'journal_id': journal_id,
                    'partner_id': partner_id,
                    'currency_id': company_currency <> current_currency and current_currency or False,
                    'amount_currency': company_currency <> current_currency and - sign * 100 or 0.0,
                    'date': operation_date
                    #'asset_id': move.account_asset_asset_id.id
                }, context=context)
            else:
                move_line_obj.create(cr, uid, {
                    'name': asset_name,
                    'ref': reference,
                    'move_id': move_id,
                    'account_id': move.account_asset_asset_id.category_id.account_depreciation_id.id,
                    'debit': 0.0,
                    'credit': depreciation_amount,
                    'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                    'journal_id': journal_id,
                    'partner_id': partner_id,
                    'currency_id': company_currency <> current_currency and current_currency or False,
                    'amount_currency': company_currency <> current_currency and - sign * 100 or 0.0,
                    'date': operation_date
                    #'asset_id': move.account_asset_asset_id.id
                },context=context)

                move_line_obj.create(cr, uid, {
                    'name': asset_name,
                    'ref': reference,
                    'move_id': move_id,
                    'account_id': move.account_asset_asset_id.category_id.account_inversiones_id.id,
                    'debit': 0.0,
                    'credit': amount - depreciation_amount,
                    'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                    'journal_id': journal_id,
                    'partner_id': partner_id,
                    'currency_id': company_currency <> current_currency and current_currency or False,
                    'amount_currency': company_currency <> current_currency and - sign * 100 or 0.0,
                    'date': operation_date
                    #'asset_id': move.account_asset_asset_id.id
                }, context=context)

                move_line_obj.create(cr, uid, {
                    'name': asset_name,
                    'ref': reference,
                    'move_id': move_id,
                    'account_id': move.account_asset_asset_id.category_id.account_asset_id.id,
                    'credit': 0.0,
                    'debit': amount,
                    'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                    'journal_id': journal_id,
                    'partner_id': partner_id,
                    'currency_id': company_currency <> current_currency and current_currency or False,
                    'amount_currency': company_currency <> current_currency and sign * 100 or 0.0,
                    #'analytic_account_id': move.asset_move_category_id.property_account_asset.id,
                    'date': operation_date,
                    #'analytic_account_id': move.account_asset_asset_id.category_id.account_analytic_id.id
                    #'asset_id': move.account_asset_asset_id.id
                }, context=context)
            #self.write(cr, uid, move.id, {'move_id': move_id}, context=context)
            created_move_ids.append(move_id)
            if can_close:
                asset_obj.move_close(cr, uid, [move.account_asset_asset_id.id], context=context)
            else:
                context.update({'high_move': True})
                context.update({'deprec_acum': move.accumulated_depreciation_amount})
                # period_ids = period_obj.find(cr, uid, move.depreciation_date, context=context)
                # period_objs = period_obj.browse(cr, uid, period_ids, context)
                # depr_date = period_objs[0].date_start

                #asset_obj.write(cr, uid, [move.account_asset_asset_id.id], {'old_depreciation_date': move.account_asset_asset_id.depreciation_date}, context=context)
               # asset_obj.write(cr, uid, [move.account_asset_asset_id.id], {'depreciation_date': depr_date}, context=context)
                asset_obj.write(cr, uid, [move.account_asset_asset_id.id], {'value_amount_depreciation': depreciation_amount}, context=context)
                #asset_obj.compute_depreciation_board(cr, uid, [move.account_asset_asset_id.id], context=context)
            self.write(cr, uid, move.id, {'last_account_move': move_id}, context=context)
            move_obj.button_validate(cr, uid, [move_id], context)
        return created_move_ids

    def operation_transfer_receive(self, cr, uid, ids, context=None):
        can_close = False
        if context is None:
            context = {}
        asset_obj = self.pool.get('account.asset.asset')
        period_obj = self.pool.get('account.period')
        depreciation_lin_obj = self.pool.get('account.asset.depreciation.line')
        move_obj = self.pool.get('account.move')
        move_line_obj = self.pool.get('account.move.line')
        currency_obj = self.pool.get('res.currency')
        created_move_ids = []
        for move in self.browse(cr, uid, ids, context=context):
            # if currency_obj.is_zero(cr, uid, move.account_asset_asset_id.currency_id, move.remaining_value):
            #     can_close = True
            operation_date = move.date#time.strftime(
            #'%Y-%m-%d')#move.account_asset_asset_id.prorata and move.account_asset_asset_id.purchase_date or
            period_ids = period_obj.find(cr, uid, operation_date, context=context)
            period_object = period_obj.browse(cr, uid, period_ids, context=context)
            period_dep_ids = period_obj.find(cr, uid, move.depreciation_date, context=context)

            period_objs = period_obj.browse(cr, uid, period_dep_ids, context)

            depreciation_line_ids = depreciation_lin_obj.search(cr, uid,
                                                                [('depreciation_date', '=', period_objs[0].date_start),
                                                                 ('asset_id', '=', move.account_asset_asset_id.id)])
            depreciation_objs = depreciation_lin_obj.browse(cr, uid, depreciation_line_ids, context)

            if not move.account_asset_asset_id.category_id.account_depreciation_id.id:
                raise osv.except_osv(_('Warning !'), _('You do not have the depreciation account configured.'))
            if not move.account_asset_asset_id.category_id.account_asset_id.id:
                raise osv.except_osv(_('Warning !'), _('You do not have the asset account configured.'))

            # if not move.account_asset_asset_id.category_id.account_inversiones_id.id:
            #     raise osv.except_osv(_('Warning !'), _('You do not have the investment account configured.'))

            if not move.account_asset_asset_id.category_id.account_dependencia_pass_id.id:
                raise osv.except_osv(_('Warning!'),
                                     _('You do not have operation among dependencies account configured.'))

            # if not move.account_asset_asset_id.category_id.account_dependencia_act_id.id:
            #     raise osv.except_osv(_('Warning !'),
            #                          _('You do not have operation among dependencies account configured.'))

            remaining_value = depreciation_objs[0].remaining_value
            amount = move.account_asset_asset_id.purchase_value
            depreciation_amount = move.accumulated_depreciation_amount
            # value_residual = move.account_asset_asset_id.value_residual
            # if not amount == value_residual:
            #     raise osv.except_osv(_('Warning !'), _('El activo tiene que haber depreciado.'))

            company_currency = move.account_asset_asset_id.company_id.currency_id.id
            current_currency = move.account_asset_asset_id.currency_id.id
            context.update({'date': operation_date})

            if not depreciation_objs:
                raise osv.except_osv(_('Warning !'), _('You do not have depreciation in the period.'))

            if not move.account_asset_asset_id.category_id.journal_id:
                raise osv.except_osv(_('Warning !'), _('You can not confirm a move without having configured the journal of assets.'))
            sign = move.account_asset_asset_id.category_id.journal_id.type = 'purchase' and 1 or -1
            asset_name = move.account_asset_asset_id.name
            reference = move.emission_number
            move_vals = {
                'name': asset_name,
                'date': operation_date,
                'ref': reference,
                'narration': move.move_description + ' : ' + asset_name,
                'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                'journal_id': move.account_asset_asset_id.category_id.journal_id.id,
                'df_asset_move_id': move.id,
                'module': 'df_asset',
            }
            move_id = move_obj.create(cr, uid, move_vals, context=context)
            journal_id = move.account_asset_asset_id.category_id.journal_id.id
            partner_id = move.account_asset_asset_id.partner_id.id
            if depreciation_amount == amount:
                move_line_obj.create(cr, uid, {
                    'name': asset_name,
                    'ref': reference,
                    'move_id': move_id,
                    'account_id': move.account_asset_asset_id.category_id.account_depreciation_id.id,
                    'debit': 0.0,
                    'credit': depreciation_amount,
                    'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                    'journal_id': journal_id,
                    'partner_id': partner_id,
                    'currency_id': company_currency <> current_currency and current_currency or False,
                    'amount_currency': company_currency <> current_currency and - sign * 100 or 0.0,
                    'date': operation_date
                    #'asset_id': move.account_asset_asset_id.id
                }, context=context)
                move_line_obj.create(cr, uid, {
                    'name': asset_name,
                    'ref': reference,
                    'move_id': move_id,
                    'account_id': move.account_asset_asset_id.category_id.account_asset_id.id,
                    'credit': 0.0,
                    'debit': amount,
                    'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                    'journal_id': journal_id,
                    'partner_id': partner_id,
                    'currency_id': company_currency <> current_currency and current_currency or False,
                    'amount_currency': company_currency <> current_currency and sign * 100 or 0.0,
                    #'analytic_account_id': move.asset_move_category_id.property_account_asset.id,
                    'date': operation_date,
                    #'analytic_account_id': move.account_asset_asset_id.category_id.account_analytic_id.id
                    #'asset_id': move.account_asset_asset_id.id
                }, context=context)
            else:
                move_line_obj.create(cr, uid, {
                    'name': asset_name,
                    'ref': reference,
                    'move_id': move_id,
                    'account_id': move.account_asset_asset_id.category_id.account_depreciation_id.id,
                    'debit': 0.0,
                    'credit': depreciation_amount,
                    'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                    'journal_id': journal_id,
                    'partner_id': partner_id,
                    'currency_id': company_currency <> current_currency and current_currency or False,
                    'amount_currency': company_currency <> current_currency and - sign * 100 or 0.0,
                    'date': operation_date
                    #'asset_id': move.account_asset_asset_id.id
                }, context=context)

                # move_line_obj.create(cr, uid, {
                #     'name': asset_name,
                #     'ref': reference,
                #     'move_id': move_id,
                #     'account_id': move.account_asset_asset_id.category_id.account_inversiones_id.id,
                #     'debit': 0.0,
                #     'credit': value_residual,
                #     'period_id': period_ids and period_ids[0] or False,
                #     'journal_id': journal_id,
                #     'partner_id': partner_id,
                #     'currency_id': company_currency <> current_currency and current_currency or False,
                #     'amount_currency': company_currency <> current_currency and - sign * 100 or 0.0,
                #     'date': operation_date
                #     #'asset_id': move.account_asset_asset_id.id
                # },context=context)

                move_line_obj.create(cr, uid, {
                    'name': asset_name,
                    'ref': reference,
                    'move_id': move_id,
                    'account_id': move.account_asset_asset_id.category_id.account_dependencia_pass_id.id,
                    'debit': 0.0,
                    'credit': amount - depreciation_amount,
                    'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                    'journal_id': journal_id,
                    'partner_id': partner_id,
                    'currency_id': company_currency <> current_currency and current_currency or False,
                    'amount_currency': company_currency <> current_currency and sign * 100 or 0.0,
                    #'analytic_account_id': move.asset_move_category_id.property_account_asset.id,
                    'date': operation_date
                    #'asset_id': move.account_asset_asset_id.id
                },context=context)
                move_line_obj.create(cr, uid, {
                    'name': asset_name,
                    'ref': reference,
                    'move_id': move_id,
                    'account_id': move.account_asset_asset_id.category_id.account_asset_id.id,
                    'credit': 0.0,
                    'debit': amount,
                    'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                    'journal_id': journal_id,
                    'partner_id': partner_id,
                    'currency_id': company_currency <> current_currency and current_currency or False,
                    'amount_currency': company_currency <> current_currency and sign * 100 or 0.0,
                    #'analytic_account_id': move.asset_move_category_id.property_account_asset.id,
                    'date': operation_date,
                    #'analytic_account_id': move.account_asset_asset_id.category_id.account_analytic_id.id
                    #'asset_id': move.account_asset_asset_id.id
                },context=context)

                # move_line_obj.create(cr, uid, {
                #     'name': asset_name,
                #     'ref': reference,
                #     'move_id': move_id,
                #     'account_id': move.account_asset_asset_id.category_id.account_dependencia_act_id.id,
                #     'credit': 0.0,
                #     'debit': amount,
                #     'period_id': period_ids and period_ids[0] or False,
                #     'journal_id': journal_id,
                #     'partner_id': partner_id,
                #     'currency_id': company_currency <> current_currency and current_currency or False,
                #     'amount_currency': company_currency <> current_currency and sign * 100 or 0.0,
                #     #'analytic_account_id': move.asset_move_category_id.property_account_asset.id,
                #     'date': operation_date
                #     #'asset_id': move.account_asset_asset_id.id
                # },context=context)
                #self.write(cr, uid, move.id, {'move_id': move_id}, context=context)
            created_move_ids.append(move_id)
            if can_close:
                asset_obj.move_close(cr, uid, [move.account_asset_asset_id.id], context=context)
            else:
                context.update({'high_move': True})
                context.update({'deprec_acum': move.accumulated_depreciation_amount})
            #asset_obj.write(cr, uid, [move.account_asset_asset_id.id], {'old_depreciation_date': move.account_asset_asset_id.depreciation_date}, context=context)
            asset_obj.write(cr, uid, [move.account_asset_asset_id.id], {'value_amount_depreciation': depreciation_amount}, context=context)
            self.write(cr, uid, move.id, {'last_account_move':move_id}, context=context)
            move_obj.button_validate(cr, uid, [move_id], context)
        return created_move_ids

    def operation_fall(self, cr, uid, ids, context=None):
        can_close = False
        if context is None:
            context = {}
        asset_obj = self.pool.get('account.asset.asset')
        asset_module_obj = self.pool.get('df.asset.module')
        period_obj = self.pool.get('account.period')
        depreciation_lin_obj = self.pool.get('account.asset.depreciation.line')
        move_obj = self.pool.get('account.move')
        move_line_obj = self.pool.get('account.move.line')
        currency_obj = self.pool.get('res.currency')
        created_move_ids = []
        asset_id = ''
        for move in self.browse(cr, uid, ids, context=context):
            # if currency_obj.is_zero(cr, uid, move.account_asset_asset_id.currency_id, move.remaining_value):
            #     can_close = True
            operation_date = move.date#time.strftime(
            #'%Y-%m-%d')#move.account_asset_asset_id.prorata and move.account_asset_asset_id.purchase_date or
            period_ids = period_obj.find(cr, uid, operation_date, context=context)
            period_object = period_obj.browse(cr, uid, period_ids, context=context)
            # period_dep_ids = period_obj.find(cr, uid, move.depreciation_date, context=context)
            period_dep_ids = period_obj.find(cr, uid, operation_date, context=context)
            company_currency = move.account_asset_asset_id.company_id.currency_id.id
            current_currency = move.account_asset_asset_id.currency_id.id
            context.update({'date': operation_date})

            period_objs = period_obj.browse(cr, uid, period_dep_ids, context)

            depreciation_line_ids = depreciation_lin_obj.search(cr, uid,
                                                                [('state', '=', 'ready'),
                                                                 ('asset_id', '=', move.account_asset_asset_id.id)])
            if depreciation_line_ids:
                raise osv.except_osv(_('Warning!'), _('You have depreciations without posting.'))

            depreciation_line_ids = depreciation_lin_obj.search(cr, uid,
                                                                [('depreciation_date', '=', period_objs[0].date_start),
                                                                 ('asset_id', '=', move.account_asset_asset_id.id)])
            depreciation_objs = depreciation_lin_obj.browse(cr, uid, depreciation_line_ids, context)

            # if not depreciation_objs:
            #     raise osv.except_osv(_('Warning !'), _('You do not have depreciation in the period.'))

            if not move.account_asset_asset_id.category_id.account_depreciation_id.id:
                raise osv.except_osv(_('Warning !'), _('You do not have the depreciation account configured.'))

            if not move.account_asset_asset_id.category_id.account_asset_id.id:
                raise osv.except_osv(_('Warning !'), _('You do not have the asset account configured.'))
            if not move.account_asset_asset_id.category_id.account_inversiones_id.id:
                raise osv.except_osv(_('Warning !'), _('You do not have the inversion account configured.'))

            # remaining_value = depreciation_objs[0].remaining_value
            amount = move.account_asset_asset_id.purchase_value
            value_residual = move.account_asset_asset_id.value_residual
            # if amount == value_residual:
            #     raise osv.except_osv(_('Warning !'), _('El activo tiene que haber depreciado.'))
            sign = move.account_asset_asset_id.category_id.journal_id.type = 'purchase' and 1 or -1
            asset_name = move.account_asset_asset_id.name
            reference = move.emission_number#move.name
            asset_id = move.account_asset_asset_id.id
            move_vals = {
                'name': asset_name,
                'date': operation_date,
                'ref': reference,
                'narration': move.move_description + ' : ' + asset_name,
                'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                'journal_id': move.account_asset_asset_id.category_id.journal_id.id,
                'df_asset_move_id': move.id,
                'module': 'df_asset',
            }
            move_id = move_obj.create(cr, uid, move_vals, context=context)
            journal_id = move.account_asset_asset_id.category_id.journal_id.id
            partner_id = move.account_asset_asset_id.partner_id.id
            # if move.account_asset_asset_id.asset_module_id:
            #     move_line_obj.create(cr, uid, {
            #         'name': asset_name,
            #         'ref': reference,
            #         'move_id': move_id,
            #         'account_id': move.account_asset_asset_id.category_id.account_asset_id.id,
            #         'debit': 0.0,
            #         'credit': amount,
            #         'period_id': period_ids and period_ids[0] or False,
            #         'journal_id': journal_id,
            #         'partner_id': partner_id,
            #         'currency_id': company_currency <> current_currency and current_currency or False,
            #         'amount_currency': company_currency <> current_currency and - sign * 100 or 0.0,
            #         'date': operation_date,
            #         #'analytic_account_id': move.account_asset_asset_id.category_id.account_analytic_id.id
            #         #'asset_id': move.account_asset_asset_id.id
            #     }, context=context)
            #
            #     move_line_obj.create(cr, uid, {
            #         'name': asset_name,
            #         'ref': reference,
            #         'move_id': move_id,
            #         'account_id': move.account_asset_asset_id.category_id.account_inversiones_id.id,
            #         'credit': 0.0,
            #         'debit': amount,
            #         'period_id': period_ids and period_ids[0] or False,
            #         'journal_id': journal_id,
            #         'partner_id': partner_id,
            #         'currency_id': company_currency <> current_currency and current_currency or False,
            #         'amount_currency': company_currency <> current_currency and sign * 100 or 0.0,
            #         #'analytic_account_id': move.asset_move_category_id.property_account_asset.id,
            #         'date': operation_date
            #         #'asset_id': move.account_asset_asset_id.id
            #     }, context=context)
            if value_residual == 0:
                move_line_obj.create(cr, uid, {
                    'name': asset_name,
                    'ref': reference,
                    'move_id': move_id,
                    'account_id': move.account_asset_asset_id.category_id.account_asset_id.id,
                    'debit': 0.0,
                    'credit': amount,
                    'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                    'journal_id': journal_id,
                    'partner_id': partner_id,
                    'currency_id': company_currency <> current_currency and current_currency or False,
                    'amount_currency': company_currency <> current_currency and - sign * 100 or 0.0,
                    'date': operation_date,
                    #'analytic_account_id': move.account_asset_asset_id.category_id.account_analytic_id.id
                    #'asset_id': move.account_asset_asset_id.id
                }, context=context)

                move_line_obj.create(cr, uid, {
                    'name': asset_name,
                    'ref': reference,
                    'move_id': move_id,
                    'account_id': move.account_asset_asset_id.category_id.account_depreciation_id.id,
                    'credit': 0.0,
                    'debit': amount - value_residual,
                    'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                    'journal_id': journal_id,
                    'partner_id': partner_id,
                    'currency_id': company_currency <> current_currency and current_currency or False,
                    'amount_currency': company_currency <> current_currency and sign * 100 or 0.0,
                    #'analytic_account_id': move.asset_move_category_id.property_account_asset.id,
                    'date': operation_date
                    #'asset_id': move.account_asset_asset_id.id
                }, context=context)
            elif value_residual == amount:
                move_line_obj.create(cr, uid, {
                    'name': asset_name,
                    'ref': reference,
                    'move_id': move_id,
                    'account_id': move.account_asset_asset_id.category_id.account_asset_id.id,
                    'debit': 0.0,
                    'credit': amount,
                    'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                    'journal_id': journal_id,
                    'partner_id': partner_id,
                    'currency_id': company_currency <> current_currency and current_currency or False,
                    'amount_currency': company_currency <> current_currency and - sign * 100 or 0.0,
                    'date': operation_date,
                    #'analytic_account_id': move.account_asset_asset_id.category_id.account_analytic_id.id
                    #'asset_id': move.account_asset_asset_id.id
                },context=context)
                move_line_obj.create(cr, uid, {
                    'name': asset_name,
                    'ref': reference,
                    'move_id': move_id,
                    'account_id': move.account_asset_asset_id.category_id.account_inversiones_id.id,
                    'credit': 0.0,
                    'debit': value_residual,
                    'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                    'journal_id': journal_id,
                    'partner_id': partner_id,
                    'currency_id': company_currency <> current_currency and current_currency or False,
                    'amount_currency': company_currency <> current_currency and sign * 100 or 0.0,
                    #'analytic_account_id': move.asset_move_category_id.property_account_asset.id,
                    'date': operation_date
                    #'asset_id': move.account_asset_asset_id.id
                }, context=context)
            else:
                move_line_obj.create(cr, uid, {
                    'name': asset_name,
                    'ref': reference,
                    'move_id': move_id,
                    'account_id': move.account_asset_asset_id.category_id.account_asset_id.id,
                    'debit': 0.0,
                    'credit': amount,
                    'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                    'journal_id': journal_id,
                    'partner_id': partner_id,
                    'currency_id': company_currency <> current_currency and current_currency or False,
                    'amount_currency': company_currency <> current_currency and - sign * 100 or 0.0,
                    'date': operation_date,
                    #'analytic_account_id': move.account_asset_asset_id.category_id.account_analytic_id.id
                    #'asset_id': move.account_asset_asset_id.id
                },context=context)

                move_line_obj.create(cr, uid, {
                    'name': asset_name,
                    'ref': reference,
                    'move_id': move_id,
                    'account_id': move.account_asset_asset_id.category_id.account_depreciation_id.id,
                    'credit': 0.0,
                    'debit': amount - value_residual,
                    'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                    'journal_id': journal_id,
                    'partner_id': partner_id,
                    'currency_id': company_currency <> current_currency and current_currency or False,
                    'amount_currency': company_currency <> current_currency and sign * 100 or 0.0,
                    #'analytic_account_id': move.asset_move_category_id.property_account_asset.id,
                    'date': operation_date
                    #'asset_id': move.account_asset_asset_id.id
                }, context=context)
                move_line_obj.create(cr, uid, {
                    'name': asset_name,
                    'ref': reference,
                    'move_id': move_id,
                    'account_id': move.account_asset_asset_id.category_id.account_inversiones_id.id,
                    'credit': 0.0,
                    'debit': value_residual,
                    'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                    'journal_id': journal_id,
                    'partner_id': partner_id,
                    'currency_id': company_currency <> current_currency and current_currency or False,
                    'amount_currency': company_currency <> current_currency and sign * 100 or 0.0,
                    #'analytic_account_id': move.asset_move_category_id.property_account_asset.id,
                    'date': operation_date
                    #'asset_id': move.account_asset_asset_id.id
                }, context=context)
            #if move.account_asset_asset_id.asset_module_id:
            #    asset_module = asset_module_obj.browse(cr, uid, move.account_asset_asset_id.asset_module_id.id, context=context)
            #    asset_module_obj.write(cr, uid, move.id, {'purchase_value': asset_module.purchase_value -amount,
            #                                              'value_residual':asset_module.value_residual - value_residual}, context=context)

            depreciation_line_ids_del = depreciation_lin_obj.search(cr, uid, [
                ('depreciation_date', '>', period_objs[0].date_start), ('asset_id', '=', asset_id)])
            if depreciation_line_ids_del:
                depreciation_lin_obj.unlink(cr, uid, depreciation_line_ids_del,context=context)

            can_close = True

            #self.write(cr, uid, move.id, {'move_id': move_id}, context=context)
            created_move_ids.append(move_id)
            self.write(cr, uid, move.id, {'last_account_move': move_id}, context=context)
            move_obj.button_validate(cr, uid, [move_id], context)
            if can_close:
                asset_obj.move_close(cr, uid, [move.account_asset_asset_id.id], context=context)
        return created_move_ids

    def operation_fall_link_module(self, cr, uid, ids, context=None):
        can_close = False
        if context is None:
            context = {}
        asset_obj = self.pool.get('account.asset.asset')
        asset_module_obj = self.pool.get('df.asset.module')
        period_obj = self.pool.get('account.period')
        depreciation_lin_obj = self.pool.get('account.asset.depreciation.line')
        move_obj = self.pool.get('account.move')
        move_line_obj = self.pool.get('account.move.line')
        currency_obj = self.pool.get('res.currency')
        created_move_ids = []
        asset_id = ''
        for move in self.browse(cr, uid, ids, context=context):
            operation_date = move.date
            period_ids = period_obj.find(cr, uid, operation_date, context=context)
            period_object = period_obj.browse(cr, uid, period_ids, context=context)
            period_dep_ids = period_obj.find(cr, uid, operation_date, context=context)
            company_currency = move.account_asset_asset_id.company_id.currency_id.id
            current_currency = move.account_asset_asset_id.currency_id.id
            context.update({'date': operation_date})

            period_objs = period_obj.browse(cr, uid, period_dep_ids, context)

            depreciation_line_ids = depreciation_lin_obj.search(cr, uid,
                                                                [('state', '=', 'ready'),
                                                                 ('asset_id', '=', move.account_asset_asset_id.id)])
            if depreciation_line_ids:
                raise osv.except_osv(_('Warning!'), _('You have depreciations without posting.'))

            depreciation_line_ids = depreciation_lin_obj.search(cr, uid,
                                                                [('depreciation_date', '=', period_objs[0].date_start),
                                                                 ('asset_id', '=', move.account_asset_asset_id.id)])
            depreciation_objs = depreciation_lin_obj.browse(cr, uid, depreciation_line_ids, context)

            if not move.account_asset_asset_id.category_id.account_depreciation_id.id:
                raise osv.except_osv(_('Warning !'), _('You do not have the depreciation account configured.'))

            if not move.account_asset_asset_id.category_id.account_asset_id.id:
                raise osv.except_osv(_('Warning !'), _('You do not have the asset account configured.'))
            if not move.account_asset_asset_id.category_id.account_transitory_id.id:
                raise osv.except_osv(_('Warning !'), _('You do not have the account transitory configured.'))

            amount = move.account_asset_asset_id.purchase_value
            value_residual = move.account_asset_asset_id.value_residual
            sign = move.account_asset_asset_id.category_id.journal_id.type = 'purchase' and 1 or -1
            asset_name = move.account_asset_asset_id.name
            reference = move.emission_number#move.name
            asset_id = move.account_asset_asset_id.id
            move_vals = {
                'name': asset_name,
                'date': operation_date,
                'ref': reference,
                'narration': move.move_description + ' : ' + asset_name,
                'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                'journal_id': move.account_asset_asset_id.category_id.journal_id.id,
                'df_asset_move_id': move.id,
                'module': 'df_asset',
            }
            move_id = move_obj.create(cr, uid, move_vals, context=context)
            journal_id = move.account_asset_asset_id.category_id.journal_id.id
            partner_id = move.account_asset_asset_id.partner_id.id
            if value_residual == 0:
                move_line_obj.create(cr, uid, {
                    'name': asset_name,
                    'ref': reference,
                    'move_id': move_id,
                    'account_id': move.account_asset_asset_id.category_id.account_asset_id.id,
                    'debit': 0.0,
                    'credit': amount,
                    'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                    'journal_id': journal_id,
                    'partner_id': partner_id,
                    'currency_id': company_currency <> current_currency and current_currency or False,
                    'amount_currency': company_currency <> current_currency and - sign * 100 or 0.0,
                    'date': operation_date,
                    #'analytic_account_id': move.account_asset_asset_id.category_id.account_analytic_id.id
                    #'asset_id': move.account_asset_asset_id.id
                }, context=context)

                move_line_obj.create(cr, uid, {
                    'name': asset_name,
                    'ref': reference,
                    'move_id': move_id,
                    'account_id': move.account_asset_asset_id.category_id.account_depreciation_id.id,
                    'credit': 0.0,
                    'debit': amount - value_residual,
                    'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                    'journal_id': journal_id,
                    'partner_id': partner_id,
                    'currency_id': company_currency <> current_currency and current_currency or False,
                    'amount_currency': company_currency <> current_currency and sign * 100 or 0.0,
                    #'analytic_account_id': move.asset_move_category_id.property_account_asset.id,
                    'date': operation_date
                    #'asset_id': move.account_asset_asset_id.id
                }, context=context)
            elif value_residual == amount:
                move_line_obj.create(cr, uid, {
                    'name': asset_name,
                    'ref': reference,
                    'move_id': move_id,
                    'account_id': move.account_asset_asset_id.category_id.account_asset_id.id,
                    'debit': 0.0,
                    'credit': amount,
                    'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                    'journal_id': journal_id,
                    'partner_id': partner_id,
                    'currency_id': company_currency <> current_currency and current_currency or False,
                    'amount_currency': company_currency <> current_currency and - sign * 100 or 0.0,
                    'date': operation_date,
                    #'analytic_account_id': move.account_asset_asset_id.category_id.account_analytic_id.id
                    #'asset_id': move.account_asset_asset_id.id
                },context=context)
                move_line_obj.create(cr, uid, {
                    'name': asset_name,
                    'ref': reference,
                    'move_id': move_id,
                    'account_id': move.account_asset_asset_id.category_id.account_transitory_id.id,
                    'credit': 0.0,
                    'debit': value_residual,
                    'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                    'journal_id': journal_id,
                    'partner_id': partner_id,
                    'currency_id': company_currency <> current_currency and current_currency or False,
                    'amount_currency': company_currency <> current_currency and sign * 100 or 0.0,
                    #'analytic_account_id': move.asset_move_category_id.property_account_asset.id,
                    'date': operation_date
                    #'asset_id': move.account_asset_asset_id.id
                }, context=context)
            else:
                move_line_obj.create(cr, uid, {
                    'name': asset_name,
                    'ref': reference,
                    'move_id': move_id,
                    'account_id': move.account_asset_asset_id.category_id.account_asset_id.id,
                    'debit': 0.0,
                    'credit': amount,
                    'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                    'journal_id': journal_id,
                    'partner_id': partner_id,
                    'currency_id': company_currency <> current_currency and current_currency or False,
                    'amount_currency': company_currency <> current_currency and - sign * 100 or 0.0,
                    'date': operation_date,
                    #'analytic_account_id': move.account_asset_asset_id.category_id.account_analytic_id.id
                    #'asset_id': move.account_asset_asset_id.id
                },context=context)

                move_line_obj.create(cr, uid, {
                    'name': asset_name,
                    'ref': reference,
                    'move_id': move_id,
                    'account_id': move.account_asset_asset_id.category_id.account_depreciation_id.id,
                    'credit': 0.0,
                    'debit': amount - value_residual,
                    'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                    'journal_id': journal_id,
                    'partner_id': partner_id,
                    'currency_id': company_currency <> current_currency and current_currency or False,
                    'amount_currency': company_currency <> current_currency and sign * 100 or 0.0,
                    #'analytic_account_id': move.asset_move_category_id.property_account_asset.id,
                    'date': operation_date
                    #'asset_id': move.account_asset_asset_id.id
                }, context=context)
                move_line_obj.create(cr, uid, {
                    'name': asset_name,
                    'ref': reference,
                    'move_id': move_id,
                    'account_id': move.account_asset_asset_id.category_id.account_transitory_id.id,
                    'credit': 0.0,
                    'debit': value_residual,
                    'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                    'journal_id': journal_id,
                    'partner_id': partner_id,
                    'currency_id': company_currency <> current_currency and current_currency or False,
                    'amount_currency': company_currency <> current_currency and sign * 100 or 0.0,
                    #'analytic_account_id': move.asset_move_category_id.property_account_asset.id,
                    'date': operation_date
                    #'asset_id': move.account_asset_asset_id.id
                }, context=context)

            depreciation_line_ids_del = depreciation_lin_obj.search(cr, uid, [
                ('depreciation_date', '>', period_objs[0].date_start), ('asset_id', '=', asset_id)])
            if depreciation_line_ids_del:
                depreciation_lin_obj.unlink(cr, uid, depreciation_line_ids_del,context=context)
            can_close = True
            created_move_ids.append(move_id)
            self.write(cr, uid, move.id, {'last_account_move': move_id}, context=context)
            move_obj.button_validate(cr, uid, [move_id], context)
            if can_close:
                asset_obj.move_close(cr, uid, [move.account_asset_asset_id.id], context=context)
        return created_move_ids

    def operation_fall_module(self, cr, uid, ids, context=None):
        can_close = False
        if context is None:
            context = {}
        asset_obj = self.pool.get('account.asset.asset')
        asset_module_obj = self.pool.get('df.asset.module')
        period_obj = self.pool.get('account.period')
        depreciation_lin_obj = self.pool.get('account.asset.depreciation.line')
        move_obj = self.pool.get('account.move')
        move_line_obj = self.pool.get('account.move.line')
        currency_obj = self.pool.get('res.currency')
        created_move_ids = []
        asset_module_id = ''
        for move in self.browse(cr, uid, ids, context=context):
            # if currency_obj.is_zero(cr, uid, move.account_asset_asset_id.currency_id, move.remaining_value):
            #     can_close = True
            operation_date = move.date#time.strftime(
            #'%Y-%m-%d')#move.account_asset_asset_id.prorata and move.account_asset_asset_id.purchase_date or
            period_ids = period_obj.find(cr, uid, operation_date, context=context)
            period_object = period_obj.browse(cr, uid, period_ids, context=context)
            period_dep_ids = period_obj.find(cr, uid, move.depreciation_date, context=context)
            company_currency = move.asset_module_id.company_id.currency_id.id
            current_currency = move.asset_module_id.currency_id.id
            context.update({'date': operation_date})

            period_objs = period_obj.browse(cr, uid, period_dep_ids, context)

            depreciation_line_ids = depreciation_lin_obj.search(cr, uid,
                                                                [('state', '=', 'ready'),
                                                                 ('asset_module_id', '=', move.asset_module_id.id)])
            if depreciation_line_ids:
                raise osv.except_osv(_('Warning!'), _('You have depreciations without posting.'))

            depreciation_line_ids = depreciation_lin_obj.search(cr, uid,
                                                                [('depreciation_date', '=', period_objs[0].date_start),
                                                                 ('asset_module_id', '=', move.asset_module_id.id)])
            depreciation_objs = depreciation_lin_obj.browse(cr, uid, depreciation_line_ids, context)

            if not depreciation_objs:
                raise osv.except_osv(_('Warning !'), _('You do not have depreciation in the period.'))

            if not move.asset_module_id.category_id.account_depreciation_id.id:
                raise osv.except_osv(_('Warning !'), _('You do not have the depreciation account configured.'))

            if not move.asset_module_id.category_id.account_asset_id.id:
                raise osv.except_osv(_('Warning !'), _('You have no assets account configured.'))

            if not move.asset_module_id.category_id.account_inversiones_id.id:
                raise osv.except_osv(_('Warning !'), _('You do not have the investment account configured.'))

            remaining_value = depreciation_objs[0].remaining_value
            value_residual = move.account_asset_asset_id.value_residual
            if amount == value_residual:
                raise osv.except_osv(_('Warning !'), _('The asset must be depreciated.'))
            amount = move.asset_module_id.purchase_value
            sign = move.asset_module_id.category_id.journal_id.type = 'purchase' and 1 or -1
            asset_module_name = move.asset_module_id.name
            reference = move.asset_module_id.code#move.name
            asset_module_id = move.asset_module_id.id
            move_vals = {
                'name': asset_module_name,
                'date': operation_date,
                'ref': reference,
                'narration': move.move_description + ' : ' + asset_module_name,
                'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                'journal_id': move.asset_module_id.category_id.journal_id.id,
                'df_asset_move_id': move.id,
                'module': 'df_asset',
                }
            move_id = move_obj.create(cr, uid, move_vals, context=context)
            journal_id = move.asset_module_id.category_id.journal_id.id
            partner_id = move.asset_module_id.partner_id.id
            if value_residual == 0:
                move_line_obj.create(cr, uid, {
                    'name': asset_module_name,
                    'ref': reference,
                    'move_id': move_id,
                    'account_id': move.asset_module_id.category_id.account_asset_id.id,
                    'debit': 0.0,
                    'credit': amount,
                    'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                    'journal_id': journal_id,
                    'partner_id': partner_id,
                    'currency_id': company_currency <> current_currency and current_currency or False,
                    'amount_currency': company_currency <> current_currency and - sign * 100 or 0.0,
                    'date': operation_date,
                    #'analytic_account_id': move.account_asset_asset_id.category_id.account_analytic_id.id
                    #'asset_id': move.account_asset_asset_id.id
                }, context=context)

                move_line_obj.create(cr, uid, {
                    'name': asset_module_name,
                    'ref': reference,
                    'move_id': move_id,
                    'account_id': move.asset_module_id.category_id.account_depreciation_id.id,
                    'credit': 0.0,
                    'debit': amount - value_residual,
                    'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                    'journal_id': journal_id,
                    'partner_id': partner_id,
                    'currency_id': company_currency <> current_currency and current_currency or False,
                    'amount_currency': company_currency <> current_currency and sign * 100 or 0.0,
                    #'analytic_account_id': move.asset_move_category_id.property_account_asset.id,
                    'date': operation_date
                    #'asset_id': move.account_asset_asset_id.id
                }, context=context)
            else:
                move_line_obj.create(cr, uid, {
                    'name': asset_module_name,
                    'ref': reference,
                    'move_id': move_id,
                    'account_id': move.asset_module_id.category_id.account_asset_id.id,
                    'debit': 0.0,
                    'credit': amount,
                    'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                    'journal_id': journal_id,
                    'partner_id': partner_id,
                    'currency_id': company_currency <> current_currency and current_currency or False,
                    'amount_currency': company_currency <> current_currency and - sign * 100 or 0.0,
                    'date': operation_date,
                    #'analytic_account_id': move.account_asset_asset_id.category_id.account_analytic_id.id
                    #'asset_id': move.account_asset_asset_id.id
                },context=context)
                move_line_obj.create(cr, uid, {
                    'name': asset_module_name,
                    'ref': reference,
                    'move_id': move_id,
                    'account_id': move.asset_module_id.category_id.account_depreciation_id.id,
                    'credit': 0.0,
                    'debit': amount - value_residual,
                    'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                    'journal_id': journal_id,
                    'partner_id': partner_id,
                    'currency_id': company_currency <> current_currency and current_currency or False,
                    'amount_currency': company_currency <> current_currency and sign * 100 or 0.0,
                    #'analytic_account_id': move.asset_move_category_id.property_account_asset.id,
                    'date': operation_date
                    #'asset_id': move.account_asset_asset_id.id
                },context=context)
                move_line_obj.create(cr, uid, {
                    'name': asset_module_name,
                    'ref': reference,
                    'move_id': move_id,
                    'account_id': move.asset_module_id.category_id.account_inversiones_id.id,
                    'credit': 0.0,
                    'debit': value_residual,
                    'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                    'journal_id': journal_id,
                    'partner_id': partner_id,
                    'currency_id': company_currency <> current_currency and current_currency or False,
                    'amount_currency': company_currency <> current_currency and sign * 100 or 0.0,
                    #'analytic_account_id': move.asset_move_category_id.property_account_asset.id,
                    'date': operation_date
                    #'asset_id': move.account_asset_asset_id.id
                },context=context)

            depreciation_line_ids_del = depreciation_lin_obj.search(cr, uid, [
                ('depreciation_date', '>', period_objs[0].date_start), ('asset_module_id', '=', asset_module_id)])
            if depreciation_line_ids_del:
                depreciation_lin_obj.unlink(cr, uid, depreciation_line_ids_del,context=context)

            can_close = True

            #self.write(cr, uid, move.id, {'move_id': move_id}, context=context)
            created_move_ids.append(move_id)
            if can_close:
                asset_obj.move_close(cr, uid, [move.asset_module_id.id], context=context)
        return created_move_ids

    def operation_valuation(self, cr, uid, ids, context=None):
        can_close = False
        if context is None:
            context = {}
        asset_obj = self.pool.get('account.asset.asset')
        period_obj = self.pool.get('account.period')
        move_obj = self.pool.get('account.move')
        depreciation_lin_obj = self.pool.get('account.asset.depreciation.line')
        move_line_obj = self.pool.get('account.move.line')
        currency_obj = self.pool.get('res.currency')
        created_move_ids = []
        for move in self.browse(cr, uid, ids, context=context):
            # if currency_obj.is_zero(cr, uid, move.account_asset_asset_id.currency_id, move.remaining_value):
            #     can_close = True
            operation_date = move.date#time.strftime(
            #'%Y-%m-%d')#move.account_asset_asset_id.prorata and move.account_asset_asset_id.purchase_date or
            period_ids = period_obj.find(cr, uid, operation_date, context=context)
            period_object = period_obj.browse(cr, uid, period_ids, context=context)
            period_dep_ids = period_obj.find(cr, uid, move.depreciation_date, context=context)

            period_objs = period_obj.browse(cr, uid, period_dep_ids, context)

            depreciation_line_ids = depreciation_lin_obj.search(cr, uid,
                                                                [('state', '=', 'ready'),
                                                                 ('asset_id', '=', move.account_asset_asset_id.id)])
            if depreciation_line_ids:
                raise osv.except_osv(_('Warning!'), _('You have depreciations without posting.'))

            depreciation_line_ids = depreciation_lin_obj.search(cr, uid,
                                                                [('depreciation_date', '=', period_objs[0].date_start),
                                                                 ('asset_id', '=', move.account_asset_asset_id.id)])
            depreciation_objs = depreciation_lin_obj.browse(cr, uid, depreciation_line_ids, context)

            if not depreciation_objs:
                raise osv.except_osv(_('Warning !'), _('You do not have depreciation in the period.'))
            if not move.account_asset_asset_id.category_id.account_asset_id.id:
                raise osv.except_osv(_('Warning !'), _('You have no assets account configured.'))

            if not move.account_asset_asset_id.category_id.account_valuation_more_id.id or \
                    not move.account_asset_asset_id.category_id.account_valuation_less_id.id:
                raise osv.except_osv(_('Warning !'), _('You do not have valuation accounts configured.'))

            # if not move.account_asset_asset_id.category_id.account_inversiones_id.id:
            #     raise osv.except_osv(_('Warning !'), _('You do not have the state inversion account configured.'))

            remaining_value = depreciation_objs[0].remaining_value

            company_currency = move.account_asset_asset_id.company_id.currency_id.id
            current_currency = move.account_asset_asset_id.currency_id.id
            context.update({'date': operation_date})

            amount = move.valuation_amount
            purchase_value = move.account_asset_asset_id.purchase_value
            value_residual = move.account_asset_asset_id.value_residual#currency_obj.compute(cr, uid, current_currency, company_currency, move.amount, context=context)
            calc_amount = amount - value_residual
            #calc_amount = move.account_asset_asset_id.purchase_value - remaining_value
            # calc_amount = amount - calc_amount
            #if calc_amount < 0:
            #calc_amount = calc_amount * -1
            if not move.account_asset_asset_id.category_id.journal_id:
                raise osv.except_osv(_('Warning !'), _('You can not confirm a move without having configured the journal of assets.'))
            sign = move.account_asset_asset_id.category_id.journal_id.type = 'purchase' and 1 or -1
            asset_name = move.account_asset_asset_id.name
            reference = move.emission_number#move.name
            move_vals = {
                'name': asset_name,
                'date': operation_date,
                'ref': reference,
                'narration': move.move_description + ' : ' + asset_name,
                'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                'journal_id': move.account_asset_asset_id.category_id.journal_id.id,
                'df_asset_move_id': move.id,
                'module': 'df_asset',
            }
            move_id = move_obj.create(cr, uid, move_vals, context=context)
            journal_id = move.account_asset_asset_id.category_id.journal_id.id
            partner_id = move.account_asset_asset_id.partner_id.id
            if calc_amount < 0:
                calc_amount = abs(calc_amount)
                nuew_purchase_value = purchase_value - calc_amount
                move_line_obj.create(cr, uid, {
                    'name': asset_name,
                    'ref': reference,
                    'move_id': move_id,
                    'account_id': move.account_asset_asset_id.category_id.account_asset_id.id,
                    'debit':0.0,
                    'credit': calc_amount,
                    'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                    'journal_id': journal_id,
                    'partner_id': partner_id,
                    'currency_id': company_currency <> current_currency and current_currency or False,
                    'amount_currency': company_currency <> current_currency and - sign * 100 or 0.0,
                    'date': operation_date,
                    #'analytic_account_id': move.account_asset_asset_id.category_id.account_analytic_id.id
                    #'asset_id': move.account_asset_asset_id.id
                },context=context)

                move_line_obj.create(cr, uid, {
                    'name': asset_name,
                    'ref': reference,
                    'move_id': move_id,
                    'account_id': move.account_asset_asset_id.category_id.account_valuation_less_id.id,
                    'credit': 0.0,
                    'debit': calc_amount,
                    'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                    'journal_id': journal_id,
                    'partner_id': partner_id,
                    'currency_id': company_currency <> current_currency and current_currency or False,
                    'amount_currency': company_currency <> current_currency and sign * 100 or 0.0,
                    #'analytic_account_id': move.asset_move_category_id.property_account_asset.id,
                    'date': operation_date
                    #'asset_id': move.account_asset_asset_id.id
                },context=context)
            else:
                nuew_purchase_value = purchase_value + calc_amount
                move_line_obj.create(cr, uid, {
                    'name': asset_name,
                    'ref': reference,
                    'move_id': move_id,
                    'account_id': move.account_asset_asset_id.category_id.account_asset_id.id,
                    'debit': calc_amount,
                    'credit': 0.0,
                    'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                    'journal_id': journal_id,
                    'partner_id': partner_id,
                    'currency_id': company_currency <> current_currency and current_currency or False,
                    'amount_currency': company_currency <> current_currency and - sign * 100 or 0.0,
                    'date': operation_date,
                    #'analytic_account_id': move.account_asset_asset_id.category_id.account_analytic_id.id
                    #'asset_id': move.account_asset_asset_id.id
                },context=context)

                move_line_obj.create(cr, uid, {
                    'name': asset_name,
                    'ref': reference,
                    'move_id': move_id,
                    'account_id': move.account_asset_asset_id.category_id.account_valuation_more_id.id,
                    'credit': calc_amount,
                    'debit': 0.0,
                    'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                    'journal_id': journal_id,
                    'partner_id': partner_id,
                    'currency_id': company_currency <> current_currency and current_currency or False,
                    'amount_currency': company_currency <> current_currency and sign * 100 or 0.0,
                    #'analytic_account_id': move.asset_move_category_id.property_account_asset.id,
                    'date': operation_date
                    #'asset_id': move.account_asset_asset_id.id
                },context=context)

            #self.write(cr, uid, move.id, {'move_id': move_id}, context=context)
            created_move_ids.append(move_id)
            if can_close:
                asset_obj.move_close(cr, uid, [move.account_asset_asset_id.id], context=context)
            else:
                context.update({'valuation': True})
                period_ids = period_obj.find(cr, uid, move.depreciation_date, context=context)
                period_objs = period_obj.browse(cr, uid, period_ids, context=context)
                depr_date = period_objs[0].date_start

                asset_obj.write(cr, uid, [move.account_asset_asset_id.id], {'old_purchase_value': move.account_asset_asset_id.purchase_value,'old_depreciation_date':move.account_asset_asset_id.depreciation_date}, context=context)
                asset_obj.write(cr, uid, [move.account_asset_asset_id.id], {'purchase_value': nuew_purchase_value,'depreciation_date':depr_date}, context=context)

                asset_obj.compute_depreciation_board(cr, uid, [move.account_asset_asset_id.id], context=context)
            self.write(cr, uid, move.id, {'last_account_move': move_id}, context=context)
            move_obj.button_validate(cr, uid, [move_id], context)
        return created_move_ids

    def operation_transfer_send(self, cr, uid, ids, context=None):
        can_close = False
        if context is None:
            context = {}
        asset_obj = self.pool.get('account.asset.asset')
        period_obj = self.pool.get('account.period')
        depreciation_lin_obj = self.pool.get('account.asset.depreciation.line')
        move_obj = self.pool.get('account.move')
        move_line_obj = self.pool.get('account.move.line')
        currency_obj = self.pool.get('res.currency')
        created_move_ids = []
        for move in self.browse(cr, uid, ids, context=context):
            # if currency_obj.is_zero(cr, uid, move.account_asset_asset_id.currency_id, move.remaining_value):
            #     can_close = True
            operation_date = move.date#time.strftime(
            #'%Y-%m-%d')#move.account_asset_asset_id.prorata and move.account_asset_asset_id.purchase_date or
            period_ids = period_obj.find(cr, uid, operation_date, context=context)
            period_object = period_obj.browse(cr, uid,period_ids, context=context)
            period_dep_ids = period_obj.find(cr, uid, move.depreciation_date, context=context)

            period_objs = period_obj.browse(cr, uid, period_dep_ids, context)

            depreciation_line_ids = depreciation_lin_obj.search(cr, uid,
                                                                [('state', '=', 'ready'),
                                                                 ('asset_id', '=', move.account_asset_asset_id.id)])
            if depreciation_line_ids:
                raise osv.except_osv(_('Warning!'), _('You have depreciations without posting.'))

            depreciation_line_ids = depreciation_lin_obj.search(cr, uid,
                                                                [('depreciation_date', '=', period_objs[0].date_start),
                                                                 ('asset_id', '=', move.account_asset_asset_id.id)])
            depreciation_objs = depreciation_lin_obj.browse(cr, uid, depreciation_line_ids, context)

            if not depreciation_objs:
                raise osv.except_osv(_('Warning !'), _('You do not have depreciation in the period.'))

            if not move.account_asset_asset_id.category_id.account_depreciation_id.id:
                raise osv.except_osv(_('Warning !'), _('You do not have the depreciation account configured.'))

            if not move.account_asset_asset_id.category_id.account_asset_id.id:
                raise osv.except_osv(_('Warning !'), _('You do not have the asset account configured.'))

            # if not move.account_asset_asset_id.category_id.account_inversiones_id.id:
            #     raise osv.except_osv(_('Warning !'), _('You do not have the inversion account configured.'))

            # if not move.account_asset_asset_id.category_id.account_dependencia_pass_id.id:
            #     raise osv.except_osv(_('Warning !'),
            #                          _('You do not have account dependencies among operations configured.'))

            if not move.account_asset_asset_id.category_id.account_dependencia_act_id.id:
                raise osv.except_osv(_('Warning !'),
                                     _('You do not have account dependencies among operations configured.'))

            remaining_value = depreciation_objs[0].remaining_value

            company_currency = move.account_asset_asset_id.company_id.currency_id.id
            current_currency = move.account_asset_asset_id.currency_id.id
            context.update({'date': operation_date})

            amount = move.account_asset_asset_id.purchase_value
            value_residual = move.account_asset_asset_id.value_residual
            # if amount == value_residual:
            #     raise osv.except_osv(_('Warning !'), _('El activo tiene que haber depreciado.'))

            if not move.account_asset_asset_id.category_id.journal_id:
                raise osv.except_osv(_('Warning !'), _('You can not confirm a move without having configured the journal of assets.'))
            sign = move.account_asset_asset_id.category_id.journal_id.type = 'purchase' and 1 or -1
            asset_name = move.account_asset_asset_id.name
            reference = move.emission_number
            move_vals = {
                'name': asset_name,
                'date': operation_date,
                'ref': reference,
                'narration': move.move_description + ' : ' + asset_name,
                'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                'journal_id': move.account_asset_asset_id.category_id.journal_id.id,
                'df_asset_move_id': move.id,
                'module': 'df_asset',
            }
            move_id = move_obj.create(cr, uid, move_vals, context=context)
            journal_id = move.account_asset_asset_id.category_id.journal_id.id
            partner_id = move.account_asset_asset_id.partner_id.id
            if amount != value_residual:
                move_line_obj.create(cr, uid, {
                    'name': asset_name,
                    'ref': reference,
                    'move_id': move_id,
                    'account_id': move.account_asset_asset_id.category_id.account_depreciation_id.id,
                    'debit': amount - value_residual,
                    'credit': 0.0,
                    'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                    'journal_id': journal_id,
                    'partner_id': partner_id,
                    'currency_id': company_currency <> current_currency and current_currency or False,
                    'amount_currency': company_currency <> current_currency and - sign * 100 or 0.0,
                    'date': operation_date
                    #'asset_id': move.account_asset_asset_id.id
                },context=context)

            # move_line_obj.create(cr, uid, {
            #     'name': asset_name,
            #     'ref': reference,
            #     'move_id': move_id,
            #     'account_id': move.account_asset_asset_id.category_id.account_inversiones_id.id,
            #     'debit': value_residual,
            #     'credit': 0.0,
            #     'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
            #     'journal_id': journal_id,
            #     'partner_id': partner_id,
            #     'currency_id': company_currency <> current_currency and current_currency or False,
            #     'amount_currency': company_currency <> current_currency and - sign * 100 or 0.0,
            #     'date': operation_date
            #     #'asset_id': move.account_asset_asset_id.id
            # },context=context)

            # move_line_obj.create(cr, uid, {
            #     'name': asset_name,
            #     'ref': reference,
            #     'move_id': move_id,
            #     'account_id': move.account_asset_asset_id.category_id.account_dependencia_pass_id.id,
            #     'credit': 0.0,
            #     'debit': amount,
            #     'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
            #     'journal_id': journal_id,
            #     'partner_id': partner_id,
            #     'currency_id': company_currency <> current_currency and current_currency or False,
            #     'amount_currency': company_currency <> current_currency and sign * 100 or 0.0,
            #     #'analytic_account_id': move.asset_move_category_id.property_account_asset.id,
            #     'date': operation_date
            #     #'asset_id': move.account_asset_asset_id.id
            # },context=context)

            move_line_obj.create(cr, uid, {
                'name': asset_name,
                'ref': reference,
                'move_id': move_id,
                'account_id': move.account_asset_asset_id.category_id.account_asset_id.id,
                'credit': amount,
                'debit': 0.0,
                'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                'journal_id': journal_id,
                'partner_id': partner_id,
                'currency_id': company_currency <> current_currency and current_currency or False,
                'amount_currency': company_currency <> current_currency and sign * 100 or 0.0,
                #'analytic_account_id': move.asset_move_category_id.property_account_asset.id,
                'date': operation_date,
                #'analytic_account_id': move.account_asset_asset_id.category_id.account_analytic_id.id
                #'asset_id': move.account_asset_asset_id.id
            },context=context)

            move_line_obj.create(cr, uid, {
                'name': asset_name,
                'ref': reference,
                'move_id': move_id,
                'account_id': move.account_asset_asset_id.category_id.account_dependencia_act_id.id,
                'credit': 0.0,
                'debit': value_residual,
                'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                'journal_id': journal_id,
                'partner_id': partner_id,
                'currency_id': company_currency <> current_currency and current_currency or False,
                'amount_currency': company_currency <> current_currency and sign * 100 or 0.0,
                #'analytic_account_id': move.asset_move_category_id.property_account_asset.id,
                'date': operation_date
                #'asset_id': move.account_asset_asset_id.id
            },context=context)
            #self.write(cr, uid, move.id, {'move_id': move_id}, context=context)
            created_move_ids.append(move_id)
            self.write(cr, uid, move.id, {'last_account_move': move_id}, context=context)
            move_obj.button_validate(cr, uid, [move_id], context)
            asset_obj.move_close(cr, uid, [move.account_asset_asset_id.id], context=context)
        return created_move_ids

    def operation_adjust_falt(self, cr, uid, ids, context=None):
        can_close = False
        if context is None:
            context = {}
        asset_obj = self.pool.get('account.asset.asset')
        period_obj = self.pool.get('account.period')
        depreciation_lin_obj = self.pool.get('account.asset.depreciation.line')
        move_obj = self.pool.get('account.move')
        move_line_obj = self.pool.get('account.move.line')
        currency_obj = self.pool.get('res.currency')
        created_move_ids = []
        asset_id = ''
        for move in self.browse(cr, uid, ids, context=context):
            # if currency_obj.is_zero(cr, uid, move.account_asset_asset_id.currency_id, move.remaining_value):
            #     can_close = True
            operation_date = move.date#time.strftime(
            #'%Y-%m-%d')#move.account_asset_asset_id.prorata and move.account_asset_asset_id.purchase_date or
            period_ids = period_obj.find(cr, uid, operation_date, context=context)
            period_object = period_obj.browse(cr, uid, period_ids, context=context)
            period_dep_ids = period_obj.find(cr, uid, move.depreciation_date, context=context)
            company_currency = move.account_asset_asset_id.company_id.currency_id.id
            current_currency = move.account_asset_asset_id.currency_id.id
            context.update({'date': operation_date})

            period_objs = period_obj.browse(cr, uid, period_dep_ids, context=context)

            depreciation_line_ids = depreciation_lin_obj.search(cr, uid,
                                                                [('state', '=', 'ready'),
                                                                 ('asset_id', '=', move.account_asset_asset_id.id)])
            if depreciation_line_ids:
                raise osv.except_osv(_('Warning!'), _('You have depreciations without posting.'))

            depreciation_line_ids = depreciation_lin_obj.search(cr, uid,
                                                                [('depreciation_date', '=', period_objs[0].date_start),
                                                                 ('asset_id', '=', move.account_asset_asset_id.id)])
            depreciation_objs = depreciation_lin_obj.browse(cr, uid, depreciation_line_ids, context=context)

            if not depreciation_objs:
                raise osv.except_osv(_('Warning !'), _('You do not have depreciation in the period.'))

            if not move.account_asset_asset_id.category_id.account_ajust_falt_id.id:
                raise osv.except_osv(_('Warning !'), _('You do not have account dependencies between operations configured.'))

            if not move.account_asset_asset_id.category_id.account_asset_id.id:
                raise osv.except_osv(_('Warning !'), _('You have no assets account configured.'))

            if not move.account_asset_asset_id.category_id.account_depreciation_id.id:
                raise osv.except_osv(_('Warning !'), _('You do not have the depreciation account configured.'))

            remaining_value = depreciation_objs[0].remaining_value
            purchase_value = move.account_asset_asset_id.purchase_value
            value_residual = move.account_asset_asset_id.value_residual

            depreciation_line_ids_ = depreciation_lin_obj.search(cr, uid,
                                                                 [('depreciation_date', '<', period_objs[0].date_start),
                                                                  ('asset_id', '=', move.account_asset_asset_id.id)],
                                                                 order='depreciation_date')
            depreciation_objs_ = depreciation_lin_obj.browse(cr, uid, depreciation_line_ids_, context=context)

            #amount = depreciation_objs_[0].remaining_value - remaining_value
            if not move.account_asset_asset_id.category_id.journal_id:
                raise osv.except_osv(_('Warning !'), _('You can not confirm a move without having configured the journal of assets.'))
            sign = move.account_asset_asset_id.category_id.journal_id.type = 'purchase' and 1 or -1
            asset_name = move.account_asset_asset_id.name
            reference = move.emission_number#move.name
            asset_id = move.account_asset_asset_id.id
            move_vals = {
                'name': asset_name,
                'date': operation_date,
                'ref': reference,
                'narration': move.move_description + ' : ' + asset_name,
                'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                'journal_id': move.account_asset_asset_id.category_id.journal_id.id,
                'df_asset_move_id': move.id,
                'module': 'df_asset',
            }
            move_id = move_obj.create(cr, uid, move_vals, context=context)
            journal_id = move.account_asset_asset_id.category_id.journal_id.id
            partner_id = move.account_asset_asset_id.partner_id.id

            move_line_obj.create(cr, uid, {
                'name': asset_name,
                'ref': reference,
                'move_id': move_id,
                'account_id': move.account_asset_asset_id.category_id.account_ajust_falt_id.id,
                'credit': 0.0,
                'debit': value_residual,
                'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                'journal_id': journal_id,
                'partner_id': partner_id,
                'currency_id': company_currency <> current_currency and current_currency or False,
                'amount_currency': company_currency <> current_currency and sign * 100 or 0.0,
                #'analytic_account_id': move.asset_move_category_id.property_account_asset.id,
                'date': operation_date
                #'asset_id': move.account_asset_asset_id.id
            }, context=context)
            if purchase_value != value_residual:
                move_line_obj.create(cr, uid, {
                    'name': asset_name,
                    'ref': reference,
                    'move_id': move_id,
                    'account_id': move.account_asset_asset_id.category_id.account_depreciation_id.id,
                    'credit': 0.0,
                    'debit': purchase_value - value_residual,
                    'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                    'journal_id': journal_id,
                    'partner_id': partner_id,
                    'currency_id': company_currency <> current_currency and current_currency or False,
                    'amount_currency': company_currency <> current_currency and sign * 100 or 0.0,
                    #'analytic_account_id': move.asset_move_category_id.property_account_asset.id,
                    'date': operation_date
                    #'asset_id': move.account_asset_asset_id.id
                }, context=context)
            move_line_obj.create(cr, uid, {
                'name': asset_name,
                'ref': reference,
                'move_id': move_id,
                'account_id': move.account_asset_asset_id.category_id.account_asset_id.id,
                'debit': 0.0,
                'credit': purchase_value,
                'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                'journal_id': journal_id,
                'partner_id': partner_id,
                'currency_id': company_currency <> current_currency and current_currency or False,
                'amount_currency': company_currency <> current_currency and - sign * 100 or 0.0,
                'date': operation_date,
                #'analytic_account_id': move.account_asset_asset_id.category_id.account_analytic_id.id
                #'asset_id': move.account_asset_asset_id.id
            }, context=context)

            #self.write(cr, uid, move.id, {'move_id': move_id}, context=context)
            created_move_ids.append(move_id)
            self.write(cr, uid, move.id, {'last_account_move': move_id}, context=context)
            move_obj.button_validate(cr, uid, [move_id], context)
        return created_move_ids

    def operation_adjust_ruination(self, cr, uid, ids, context=None):
        can_close = False
        if context is None:
            context = {}
        asset_obj = self.pool.get('account.asset.asset')
        period_obj = self.pool.get('account.period')
        depreciation_lin_obj = self.pool.get('account.asset.depreciation.line')
        move_obj = self.pool.get('account.move')
        move_line_obj = self.pool.get('account.move.line')
        currency_obj = self.pool.get('res.currency')
        created_move_ids = []
        asset_id = ''
        for move in self.browse(cr, uid, ids, context=context):
            # if currency_obj.is_zero(cr, uid, move.account_asset_asset_id.currency_id, move.remaining_value):
            #     can_close = True
            operation_date = move.date#time.strftime(
            #'%Y-%m-%d')#move.account_asset_asset_id.prorata and move.account_asset_asset_id.purchase_date or
            period_ids = period_obj.find(cr, uid, operation_date, context=context)
            period_object = period_obj.browse(cr, uid, period_ids, context=context)
            period_dep_ids = period_obj.find(cr, uid, move.depreciation_date, context=context)
            company_currency = move.account_asset_asset_id.company_id.currency_id.id
            current_currency = move.account_asset_asset_id.currency_id.id
            context.update({'date': operation_date})

            period_objs = period_obj.browse(cr, uid, period_dep_ids, context=context)

            depreciation_line_ids = depreciation_lin_obj.search(cr, uid,
                                                                [('state', '=', 'ready'),
                                                                 ('asset_id', '=', move.account_asset_asset_id.id)])
            if depreciation_line_ids:
                raise osv.except_osv(_('Warning!'), _('You have depreciations without posting.'))

            depreciation_line_ids = depreciation_lin_obj.search(cr, uid,
                                                                [('depreciation_date', '=', period_objs[0].date_start),
                                                                 ('asset_id', '=', move.account_asset_asset_id.id)])
            depreciation_objs = depreciation_lin_obj.browse(cr, uid, depreciation_line_ids, context=context)

            if not depreciation_objs:
                raise osv.except_osv(_('Warning !'), _('You do not have depreciation in the period.'))

            if not move.account_asset_asset_id.category_id.account_ajust_perd_id.id:
                raise osv.except_osv(_('Warning !'), _('You do not have configured the adjustment account for lost.'))

            if not move.account_asset_asset_id.category_id.account_asset_id.id:
                raise osv.except_osv(_('Warning !'), _('You have no assets account configured.'))

            if not move.account_asset_asset_id.category_id.account_depreciation_id.id:
                raise osv.except_osv(_('Warning !'), _('You do not have the depreciation account configured.'))

            remaining_value = depreciation_objs[0].remaining_value
            purchase_value = move.account_asset_asset_id.purchase_value
            value_residual = move.account_asset_asset_id.value_residual

            depreciation_line_ids_ = depreciation_lin_obj.search(cr, uid,
                                                                 [('depreciation_date', '<', period_objs[0].date_start),
                                                                  ('asset_id', '=', move.account_asset_asset_id.id)],
                                                                 order='depreciation_date')
            depreciation_objs_ = depreciation_lin_obj.browse(cr, uid, depreciation_line_ids_, context)

            #amount = depreciation_objs_[0].remaining_value - remaining_value
            if not move.account_asset_asset_id.category_id.journal_id:
                raise osv.except_osv(_('Warning !'), _('You can not confirm a move without having configured the journal of assets.'))
            sign = move.account_asset_asset_id.category_id.journal_id.type = 'purchase' and 1 or -1
            asset_name = move.account_asset_asset_id.name
            reference = move.emission_number#move.name
            asset_id = move.account_asset_asset_id.id
            move_vals = {
                'name': asset_name,
                'date': operation_date,
                'ref': reference,
                'narration': move.move_description + ' : ' + asset_name,
                'period_id': [period_id for period_id in period_object if not period_id.special][0].id,
                'journal_id': move.account_asset_asset_id.category_id.journal_id.id,
                'df_asset_move_id': move.id,
                'module': 'df_asset',
            }
            move_id = move_obj.create(cr, uid, move_vals, context=context)
            journal_id = move.account_asset_asset_id.category_id.journal_id.id
            partner_id = move.account_asset_asset_id.partner_id.id

            move_line_obj.create(cr, uid, {
                'name': asset_name,
                'ref': reference,
                'move_id': move_id,
                'account_id': move.account_asset_asset_id.category_id.account_ajust_perd_id.id,
                'credit': 0.0,
                'debit': value_residual,
                'period_id': [period_id for period_id in period_object if not period_id.special][0].id,
                'journal_id': journal_id,
                'partner_id': partner_id,
                'currency_id': company_currency <> current_currency and current_currency or False,
                'amount_currency': company_currency <> current_currency and sign * 100 or 0.0,
                #'analytic_account_id': move.asset_move_category_id.property_account_asset.id,
                'date': operation_date
                #'asset_id': move.account_asset_asset_id.id
            }, context=context)
            if purchase_value != value_residual:
                move_line_obj.create(cr, uid, {
                    'name': asset_name,
                    'ref': reference,
                    'move_id': move_id,
                    'account_id': move.account_asset_asset_id.category_id.account_depreciation_id.id,
                    'credit': 0.0,
                    'debit': purchase_value - value_residual,
                    'period_id': [period_id for period_id in period_object if not period_id.special][0].id,
                    'journal_id': journal_id,
                    'partner_id': partner_id,
                    'currency_id': company_currency <> current_currency and current_currency or False,
                    'amount_currency': company_currency <> current_currency and sign * 100 or 0.0,
                    #'analytic_account_id': move.asset_move_category_id.property_account_asset.id,
                    'date': operation_date
                    #'asset_id': move.account_asset_asset_id.id
                }, context=context)

            move_line_obj.create(cr, uid, {
                'name': asset_name,
                'ref': reference,
                'move_id': move_id,
                'account_id': move.account_asset_asset_id.category_id.account_asset_id.id,
                'debit': 0.0,
                'credit': purchase_value,
                'period_id': [period_id for period_id in period_object if not period_id.special][0].id,
                'journal_id': journal_id,
                'partner_id': partner_id,
                'currency_id': company_currency <> current_currency and current_currency or False,
                'amount_currency': company_currency <> current_currency and - sign * 100 or 0.0,
                'date': operation_date,
                #'analytic_account_id': move.account_asset_asset_id.category_id.account_analytic_id.id
                #'asset_id': move.account_asset_asset_id.id
            }, context=context)

            #self.write(cr, uid, move.id, {'move_id': move_id}, context=context)
            created_move_ids.append(move_id)
            self.write(cr, uid, move.id, {'last_account_move': move_id}, context=context)
            move_obj.button_validate(cr, uid, [move_id], context)
        return created_move_ids

    def operation_adjust_remaining(self, cr, uid, ids, context=None):
        can_close = False
        if context is None:
            context = {}
        asset_obj = self.pool.get('account.asset.asset')
        period_obj = self.pool.get('account.period')
        depreciation_lin_obj = self.pool.get('account.asset.depreciation.line')
        move_obj = self.pool.get('account.move')
        move_line_obj = self.pool.get('account.move.line')
        currency_obj = self.pool.get('res.currency')
        created_move_ids = []
        asset_id = ''
        for move in self.browse(cr, uid, ids, context=context):
            # if currency_obj.is_zero(cr, uid, move.account_asset_asset_id.currency_id, move.remaining_value):
            #     can_close = True
            operation_date = move.date#time.strftime(
            #'%Y-%m-%d')#move.account_asset_asset_id.prorata and move.account_asset_asset_id.purchase_date or
            period_ids = period_obj.find(cr, uid, operation_date, context=context)
            period_object = period_obj.browse(cr, uid, period_ids, context=context)
            period_dep_ids = period_obj.find(cr, uid, move.depreciation_date, context=context)
            company_currency = move.account_asset_asset_id.company_id.currency_id.id
            current_currency = move.account_asset_asset_id.currency_id.id
            context.update({'date': operation_date})

            period_objs = period_obj.browse(cr, uid, period_dep_ids, context=context)

            depreciation_line_ids = depreciation_lin_obj.search(cr, uid,
                                                                [('depreciation_date', '=', period_objs[0].date_start),
                                                                 ('asset_id', '=', move.account_asset_asset_id.id)])
            depreciation_objs = depreciation_lin_obj.browse(cr, uid, depreciation_line_ids, context=context)

            if not depreciation_objs:
                raise osv.except_osv(_('Warning !'), _('You do not have depreciation in the period.'))

            if not move.account_asset_asset_id.category_id.account_ajust_sobr_id.id:
                raise osv.except_osv(_('Warning !'), _('You do not have configured account adjustment remaining.'))

            if not move.account_asset_asset_id.category_id.account_asset_id.id:
                raise osv.except_osv(_('Warning !'), _('You have no assets account configured.'))

            #remaining_value = depreciation_objs[0].remaining_value

            depreciation_line_ids_ = depreciation_lin_obj.search(cr, uid,
                                                                 [('depreciation_date', '<', period_objs[0].date_start),
                                                                  ('asset_id', '=', move.account_asset_asset_id.id)],
                                                                 order='depreciation_date')
            depreciation_objs_ = depreciation_lin_obj.browse(cr, uid, depreciation_line_ids_, context=context)

            #amount = depreciation_objs_[0].remaining_value - remaining_value

            if not move.account_asset_asset_id.category_id.journal_id:
                raise osv.except_osv(_('Warning !'), _('You can not confirm a move without having configured the journal of assets.'))

            sign = move.account_asset_asset_id.category_id.journal_id.type = 'purchase' and 1 or -1
            asset_name = move.account_asset_asset_id.name
            reference = move.emission_number#move.name
            asset_id = move.account_asset_asset_id.id
            move_vals = {
                'name': asset_name,
                'date': operation_date,
                'ref': reference,
                'narration': move.move_description + ' : ' + asset_name,
                'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                'journal_id': move.account_asset_asset_id.category_id.journal_id.id,
                'df_asset_move_id': move.id,
                'module': 'df_asset',
            }
            move_id = move_obj.create(cr, uid, move_vals, context=context)
            journal_id = move.account_asset_asset_id.category_id.journal_id.id
            partner_id = move.account_asset_asset_id.partner_id.id

            move_line_obj.create(cr, uid, {
                'name': asset_name,
                'ref': reference,
                'move_id': move_id,
                'account_id': move.account_asset_asset_id.category_id.account_ajust_sobr_id.id,
                'credit': move.account_asset_asset_id.purchase_value,
                'debit': 0.0,
                'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                'journal_id': journal_id,
                'partner_id': partner_id,
                'currency_id': company_currency <> current_currency and current_currency or False,
                'amount_currency': company_currency <> current_currency and sign * 100 or 0.0,
                #'analytic_account_id': move.asset_move_category_id.property_account_asset.id,
                'date': operation_date
                #'asset_id': move.account_asset_asset_id.id
            }, context=context)

            move_line_obj.create(cr, uid, {
                'name': asset_name,
                'ref': reference,
                'move_id': move_id,
                'account_id': move.account_asset_asset_id.category_id.account_asset_id.id,
                'debit': move.account_asset_asset_id.purchase_value,
                'credit': 0.0,
                'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                'journal_id': journal_id,
                'partner_id': partner_id,
                'currency_id': company_currency <> current_currency and current_currency or False,
                'amount_currency': company_currency <> current_currency and - sign * 100 or 0.0,
                'date': operation_date,
                #'analytic_account_id': move.account_asset_asset_id.category_id.account_analytic_id.id
                #'asset_id': move.account_asset_asset_id.id
            }, context=context)
            #self.write(cr, uid, move.id, {'move_id': move_id}, context=context)
            created_move_ids.append(move_id)
            self.write(cr, uid, move.id, {'last_account_move': move_id}, context=context)
            move_obj.button_validate(cr, uid, [move_id], context)
        return created_move_ids

    def operation_donationre(self, cr, uid, ids, context=None):
        can_close = False
        if context is None:
            context = {}
        asset_obj = self.pool.get('account.asset.asset')
        period_obj = self.pool.get('account.period')
        move_obj = self.pool.get('account.move')
        move_line_obj = self.pool.get('account.move.line')
        currency_obj = self.pool.get('res.currency')
        created_move_ids = []
        for move in self.browse(cr, uid, ids, context=context):
            # if currency_obj.is_zero(cr, uid, move.account_asset_asset_id.currency_id, move.remaining_value):
            #     can_close = True
            operation_date = move.date#time.strftime(
            #'%Y-%m-%d')#move.account_asset_asset_id.prorata and move.account_asset_asset_id.purchase_date or
            period_ids = period_obj.find(cr, uid, operation_date, context=context)
            period_object = period_obj.browse(cr, uid, period_ids, context=context)
            company_currency = move.account_asset_asset_id.company_id.currency_id.id
            current_currency = move.account_asset_asset_id.currency_id.id
            context.update({'date': operation_date})
            if not move.account_asset_asset_id.category_id.account_asset_id.id:
                raise osv.except_osv(_('Warning !'), _('You have no assets account configured.'))
            if not move.account_asset_asset_id.category_id.account_donationre_id.id:
                raise osv.except_osv(_('Warning !'), _('You do not have a donation account configured.'))

            amount = move.account_asset_asset_id.purchase_value
            if not move.account_asset_asset_id.category_id.journal_id:
                raise osv.except_osv(_('Warning !'), _('You can not confirm a move without having configured the journal of assets.'))
            sign = move.account_asset_asset_id.category_id.journal_id.type = 'purchase' and 1 or -1
            asset_name = move.account_asset_asset_id.name
            reference = move.emission_number
            move_vals = {
                'name': asset_name,
                'date': operation_date,
                'ref': reference,
                'narration': move.move_description + ' : ' + asset_name,
                'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                'journal_id': move.account_asset_asset_id.category_id.journal_id.id,
                'df_asset_move_id': move.id,
                'module': 'df_asset',
            }
            move_id = move_obj.create(cr, uid, move_vals, context=context)
            journal_id = move.account_asset_asset_id.category_id.journal_id.id
            partner_id = move.account_asset_asset_id.partner_id.id
            move_line_obj.create(cr, uid, {
                'name': asset_name,
                'ref': reference,
                'move_id': move_id,
                'account_id': move.account_asset_asset_id.category_id.account_asset_id.id,
                #'debit': 0.0,
                #'credit': amount,
                'debit': amount,
                'credit': 0.0,
                'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                'journal_id': journal_id,
                'partner_id': partner_id,
                'currency_id': company_currency <> current_currency and current_currency or False,
                'amount_currency': company_currency <> current_currency and - sign * 100 or 0.0,
                'date': operation_date,
                #'analytic_account_id': move.account_asset_asset_id.category_id.account_analytic_id.id
                #'asset_id': move.account_asset_asset_id.id
            }, context=context)

            move_line_obj.create(cr, uid, {
                'name': asset_name,
                'ref': reference,
                'move_id': move_id,
                'account_id': move.account_asset_asset_id.category_id.account_donationre_id.id,
                #'credit': 0.0,
                #'debit': amount,
                'credit': amount,
                'debit': 0.0,
                'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                'journal_id': journal_id,
                'partner_id': partner_id,
                'currency_id': company_currency <> current_currency and current_currency or False,
                'amount_currency': company_currency <> current_currency and sign * 100 or 0.0,
                #'analytic_account_id': move.asset_move_category_id.property_account_asset.id,
                'date': operation_date
                #'asset_id': move.account_asset_asset_id.id
            }, context=context)
            #self.write(cr, uid, move.id, {'move_id': move_id}, context=context)
            created_move_ids.append(move_id)
            self.write(cr, uid, move.id, {'last_account_move': move_id}, context=context)
            move_obj.button_validate(cr, uid, [move_id], context)
            if can_close:
                asset_obj.move_close(cr, uid, [move.account_asset_asset_id.id], context=context)
        return created_move_ids

    def operation_donationee(self, cr, uid, ids, context=None):
        can_close = False
        if context is None:
            context = {}
        asset_obj = self.pool.get('account.asset.asset')
        period_obj = self.pool.get('account.period')
        move_obj = self.pool.get('account.move')
        move_line_obj = self.pool.get('account.move.line')
        currency_obj = self.pool.get('res.currency')
        created_move_ids = []
        for move in self.browse(cr, uid, ids, context=context):
            # if currency_obj.is_zero(cr, uid, move.account_asset_asset_id.currency_id, move.remaining_value):
            #     can_close = True
            operation_date = move.date#time.strftime(
            ##'%Y-%m-%d')#move.account_asset_asset_id.prorata and move.account_asset_asset_id.purchase_date or
            period_ids = period_obj.find(cr, uid, operation_date, context=context)
            period_object = period_obj.browse(cr, uid, period_ids, context=context)
            company_currency = move.account_asset_asset_id.company_id.currency_id.id
            current_currency = move.account_asset_asset_id.currency_id.id
            context.update({'date': operation_date})
            if not move.account_asset_asset_id.category_id.account_asset_id.id:
                raise osv.except_osv(_('Warning !'), _('You have no assets account configured.'))
            if not move.account_asset_asset_id.category_id.account_donationee_id.id:
                raise osv.except_osv(_('Warning !'), _('You do not have a donation account configured.'))
            if not move.account_asset_asset_id.category_id.account_depreciation_id.id:
                raise osv.except_osv(_('Warning !'), _('You do not have the depreciation account configured.'))

            amount = move.account_asset_asset_id.purchase_value
            value_residual = move.account_asset_asset_id.value_residual
            if not move.account_asset_asset_id.category_id.journal_id:
                raise osv.except_osv(_('Warning !'), _('You can not confirm a move without having configured the journal of assets.'))
            sign = move.account_asset_asset_id.category_id.journal_id.type = 'purchase' and 1 or -1
            asset_name = move.account_asset_asset_id.name
            reference = move.emission_number
            move_vals = {
                'name': asset_name,
                'date': operation_date,
                'ref': reference,
                'narration': move.move_description + ' : ' + asset_name ,
                'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                'journal_id': move.account_asset_asset_id.category_id.journal_id.id,
                'df_asset_move_id': move.id,
                'module': 'df_asset',
            }
            move_id = move_obj.create(cr, uid, move_vals, context=context)
            journal_id = move.account_asset_asset_id.category_id.journal_id.id
            partner_id = move.partner_id.id
            if amount != value_residual:
                move_line_obj.create(cr, uid, {
                    'name': asset_name,
                    'ref': reference,
                    'move_id': move_id,
                    'account_id': move.account_asset_asset_id.category_id.account_depreciation_id.id,
                    'debit': amount - value_residual,
                    'credit': 0.0,
                    'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                    'journal_id': journal_id,
                    'partner_id': partner_id,
                    'currency_id': company_currency <> current_currency and current_currency or False,
                    'amount_currency': company_currency <> current_currency and - sign * 100 or 0.0,
                    'date': operation_date
                    #'asset_id': move.account_asset_asset_id.id
                },context=context)
            move_line_obj.create(cr, uid, {
                'name': asset_name,
                'ref': reference,
                'move_id': move_id,
                'account_id': move.account_asset_asset_id.category_id.account_asset_id.id,
                'debit': 0.0,
                'credit': amount,
                'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                'journal_id': journal_id,
                'partner_id': partner_id,
                'currency_id': company_currency <> current_currency and current_currency or False,
                'amount_currency': company_currency <> current_currency and - sign * 100 or 0.0,
                'date': operation_date,
                #'analytic_account_id': move.account_asset_asset_id.category_id.account_analytic_id.id
                #'asset_id': move.account_asset_asset_id.id
            }, context=context)

            move_line_obj.create(cr, uid, {
                'name': asset_name,
                'ref': reference,
                'move_id': move_id,
                'account_id': move.account_asset_asset_id.category_id.account_donationee_id.id,
                'credit': 0.0,
                'debit': value_residual,
                'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                'journal_id': journal_id,
                'partner_id': partner_id,
                'currency_id': company_currency <> current_currency and current_currency or False,
                'amount_currency': company_currency <> current_currency and sign * 100 or 0.0,
                #'analytic_account_id': move.asset_move_category_id.property_account_asset.id,
                'date': operation_date
                #'asset_id': move.account_asset_asset_id.id
            }, context=context)
            #self.write(cr, uid, move.id, {'move_id': move_id}, context=context)
            created_move_ids.append(move_id)
            self.write(cr, uid, move.id, {'last_account_move': move_id}, context=context)
            move_obj.button_validate(cr, uid, [move_id], context)
            asset_obj.move_close(cr, uid, [move.account_asset_asset_id.id],  context=context)
        return created_move_ids

    def operation_donationrn(self, cr, uid, ids, context=None):
        '''
        Function that generates the accounting entry of donations received national movement.
        @param cr: database cursor
        @param uid: current user id
        @type uid: integer
        @param ids: object id or list of object ids
        @param context: (optional) context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        @type context: dictionary
        @return: Returns the move id.        .
        @raise Warning: * If the asset category has not configured the asset account.
        @raise Warning: * If the asset category has not configured the account for donations received national.
        @raise Warning: * If the category does not have configured the asset journal.
        '''
        can_close = False
        if context is None:
            context = {}
        asset_obj = self.pool.get('account.asset.asset')
        period_obj = self.pool.get('account.period')
        move_obj = self.pool.get('account.move')
        move_line_obj = self.pool.get('account.move.line')
        currency_obj = self.pool.get('res.currency')
        created_move_ids = []
        for move in self.browse(cr, uid, ids, context=context):
            # if currency_obj.is_zero(cr, uid, move.account_asset_asset_id.currency_id, move.remaining_value):
            #     can_close = True
            operation_date = move.date#time.strftime(
            #'%Y-%m-%d')#move.account_asset_asset_id.prorata and move.account_asset_asset_id.purchase_date or
            period_ids = period_obj.find(cr, uid, operation_date, context=context)
            period_object = period_obj.browse(cr, uid, period_ids, context=context)
            company_currency = move.account_asset_asset_id.company_id.currency_id.id
            current_currency = move.account_asset_asset_id.currency_id.id
            context.update({'date': operation_date})
            if not move.account_asset_asset_id.category_id.account_asset_id.id:
                raise osv.except_osv(_('Warning !'), _('You have no assets account configured.'))
            if not move.account_asset_asset_id.category_id.account_donationrn_id.id:
                raise osv.except_osv(_('Warning !'), _('You do not have a donation account configured.'))

            amount = move.account_asset_asset_id.purchase_value
            if not move.account_asset_asset_id.category_id.journal_id:
                raise osv.except_osv(_('Warning !'), _('You can not confirm a move without having configured the journal of assets.'))
            sign = move.account_asset_asset_id.category_id.journal_id.type = 'purchase' and 1 or -1
            asset_name = move.account_asset_asset_id.name
            reference = move.emission_number
            move_vals = {
                'name': asset_name,
                'date': operation_date,
                'ref': reference,
                'narration': move.move_description + ' : ' + asset_name,
                'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                'journal_id': move.account_asset_asset_id.category_id.journal_id.id,
                'df_asset_move_id': move.id,
                'module': 'df_asset',
            }
            move_id = move_obj.create(cr, uid, move_vals, context=context)
            journal_id = move.account_asset_asset_id.category_id.journal_id.id
            partner_id = move.account_asset_asset_id.partner_id.id

            move_line_obj.create(cr, uid, {
                'name': asset_name,
                'ref': reference,
                'move_id': move_id,
                'account_id': move.account_asset_asset_id.category_id.account_asset_id.id,
                #'debit': 0.0,
                #'credit': amount,
                'debit': amount,
                'credit': 0.0,
                'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                'journal_id': journal_id,
                'partner_id': partner_id,
                'currency_id': company_currency <> current_currency and current_currency or False,
                'amount_currency': company_currency <> current_currency and - sign * 100 or 0.0,
                'date': operation_date,
                #'analytic_account_id': move.account_asset_asset_id.category_id.account_analytic_id.id
                #'asset_id': move.account_asset_asset_id.id
            }, context=context)

            move_line_obj.create(cr, uid, {
                'name': asset_name,
                'ref': reference,
                'move_id': move_id,
                'account_id': move.account_asset_asset_id.category_id.account_donationrn_id.id,
                #'credit': 0.0,
                #'debit': amount,
                'credit': amount,
                'debit': 0.0,
                'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                'journal_id': journal_id,
                'partner_id': partner_id,
                'currency_id': company_currency <> current_currency and current_currency or False,
                'amount_currency': company_currency <> current_currency and sign * 100 or 0.0,
                #'analytic_account_id': move.asset_move_category_id.property_account_asset.id,
                'date': operation_date
                #'asset_id': move.account_asset_asset_id.id
            }, context=context)
            #self.write(cr, uid, move.id, {'move_id': move_id}, context=context)
            created_move_ids.append(move_id)
            self.write(cr, uid, move.id, {'last_account_move': move_id}, context=context)
            move_obj.button_validate(cr, uid, [move_id], context)
            if can_close:
                asset_obj.move_close(cr, uid, [move.account_asset_asset_id.id], context=context)
        return created_move_ids

    def operation_donationen(self, cr, uid, ids, context=None):
        '''
        Function that generates the corresponding accounting entry to the movement of national delivered donations.
        @param cr: database cursor
        @param uid: current user id
        @type uid: integer
        @param ids: object id or list of object ids
        @param context: (optional) context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        @type context: dictionary
        @return: Returns the move id.        .
        @raise Warning: * If the asset category has not configured the asset account.
        @raise Warning: * If the category of asset has not set the account for national delivered donations.
        @raise Warning: * If the category does not have configured the asset journal.
        '''
        if context is None:
            context = {}
        asset_obj = self.pool.get('account.asset.asset')
        period_obj = self.pool.get('account.period')
        move_obj = self.pool.get('account.move')
        move_line_obj = self.pool.get('account.move.line')
        currency_obj = self.pool.get('res.currency')
        created_move_ids = []
        for move in self.browse(cr, uid, ids, context=context):
            # if currency_obj.is_zero(cr, uid, move.account_asset_asset_id.currency_id, move.remaining_value):
            #     can_close = True
            operation_date = move.date#time.strftime(
            #'%Y-%m-%d')#move.account_asset_asset_id.prorata and move.account_asset_asset_id.purchase_date or
            period_ids = period_obj.find(cr, uid, operation_date, context=context)
            period_object = period_obj.browse(cr, uid, period_ids, context=context)
            company_currency = move.account_asset_asset_id.company_id.currency_id.id
            current_currency = move.account_asset_asset_id.currency_id.id
            context.update({'date': operation_date})
            if not move.account_asset_asset_id.category_id.account_asset_id.id:
                raise osv.except_osv(_('Warning !'), _('You have no assets account configured.'))
            if not move.account_asset_asset_id.category_id.account_donationen_id.id:
                raise osv.except_osv(_('Warning !'), _('You do not have a donation account configured.'))
            if not move.account_asset_asset_id.category_id.account_depreciation_id.id:
                raise osv.except_osv(_('Warning !'), _('You do not have the depreciation account configured.'))

            amount = move.account_asset_asset_id.purchase_value
            value_residual = move.account_asset_asset_id.value_residual
            if not move.account_asset_asset_id.category_id.journal_id:
                raise osv.except_osv(_('Warning !'), _('You can not confirm a move without having configured the journal of assets.'))
            sign = move.account_asset_asset_id.category_id.journal_id.type = 'purchase' and 1 or -1
            asset_name = move.account_asset_asset_id.name
            reference = move.emission_number
            move_vals = {
                'name': asset_name,
                'date': operation_date,
                'ref': reference,
                'narration': move.move_description + ' : ' + asset_name ,
                'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                'journal_id': move.account_asset_asset_id.category_id.journal_id.id,
                'df_asset_move_id': move.id,
                'module': 'df_asset',
            }
            move_id = move_obj.create(cr, uid, move_vals, context=context)
            journal_id = move.account_asset_asset_id.category_id.journal_id.id
            partner_id = move.partner_id.id
            if amount != value_residual:
                move_line_obj.create(cr, uid, {
                    'name': asset_name,
                    'ref': reference,
                    'move_id': move_id,
                    'account_id': move.account_asset_asset_id.category_id.account_depreciation_id.id,
                    'credit': 0.0,
                    'debit': amount - value_residual,
                    'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                    'journal_id': journal_id,
                    'partner_id': partner_id,
                    'currency_id': company_currency <> current_currency and current_currency or False,
                    'amount_currency': company_currency <> current_currency and sign * 100 or 0.0,
                    #'analytic_account_id': move.asset_move_category_id.property_account_asset.id,
                    'date': operation_date
                    #'asset_id': move.account_asset_asset_id.id
                }, context=context)
            move_line_obj.create(cr, uid, {
                'name': asset_name,
                'ref': reference,
                'move_id': move_id,
                'account_id': move.account_asset_asset_id.category_id.account_asset_id.id,
                'debit': 0.0,
                'credit': amount,
                'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                'journal_id': journal_id,
                'partner_id': partner_id,
                'currency_id': company_currency <> current_currency and current_currency or False,
                'amount_currency': company_currency <> current_currency and - sign * 100 or 0.0,
                'date': operation_date,
                #'analytic_account_id': move.account_asset_asset_id.category_id.account_analytic_id.id
                #'asset_id': move.account_asset_asset_id.id
            }, context=context)
            move_line_obj.create(cr, uid, {
                'name': asset_name,
                'ref': reference,
                'move_id': move_id,
                'account_id': move.account_asset_asset_id.category_id.account_donationen_id.id,
                'credit': 0.0,
                'debit': value_residual,
                'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                'journal_id': journal_id,
                'partner_id': partner_id,
                'currency_id': company_currency <> current_currency and current_currency or False,
                'amount_currency': company_currency <> current_currency and sign * 100 or 0.0,
                #'analytic_account_id': move.asset_move_category_id.property_account_asset.id,
                'date': operation_date
                #'asset_id': move.account_asset_asset_id.id
            }, context=context)
            #self.write(cr, uid, move.id, {'move_id': move_id}, context=context)
            created_move_ids.append(move_id)
            self.write(cr, uid, move.id, {'last_account_move': move_id}, context=context)
            move_obj.button_validate(cr, uid, [move_id], context)
            asset_obj.move_close(cr, uid, [move.account_asset_asset_id.id], context=context)
        return created_move_ids

    def operation_lower_restructuring(self, cr, uid, ids, context=None):
        '''
        Function that generates the corresponding accounting entry to the movement of 'down restructuring'.
        @param cr: database cursor
        @param uid: current user id
        @type uid: integer
        @param ids: object id or list of object ids
        @param context: (optional) context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        @type context: dictionary
        @return: Returns the move id.
        @raise Warning: * If the asset has depreciation without posting.
        @raise Warning: * If the asset has not depreciation in the period.
        @raise Warning: * If the asset category has not configured the depreciation account.
        @raise Warning: * If the asset category has not configured the asset account.
        @raise Warning: * If the category is not configured active state investment account.
        @raise Warning: * If the category does not have configured the asset journal.
        '''
        if context is None:
            context = {}
        asset_obj = self.pool.get('account.asset.asset')
        period_obj = self.pool.get('account.period')
        depreciation_lin_obj = self.pool.get('account.asset.depreciation.line')
        move_obj = self.pool.get('account.move')
        move_line_obj = self.pool.get('account.move.line')
        currency_obj = self.pool.get('res.currency')
        created_move_ids = []
        asset_id = ''
        for move in self.browse(cr, uid, ids, context=context):
            # if currency_obj.is_zero(cr, uid, move.account_asset_asset_id.currency_id, move.remaining_value):
            #     can_close = True
            operation_date = move.depreciation_date#time.strftime(
            #'%Y-%m-%d')#move.account_asset_asset_id.prorata and move.account_asset_asset_id.purchase_date or
            period_ids = period_obj.find(cr, uid, operation_date, context=context)
            period_object = period_obj.browse(cr, uid, period_ids, context=context)
            period_dep_ids = period_obj.find(cr, uid, move.depreciation_date, context=context)
            company_currency = move.account_asset_asset_id.company_id.currency_id.id
            current_currency = move.account_asset_asset_id.currency_id.id
            context.update({'date': operation_date})

            period_objs = period_obj.browse(cr, uid, period_dep_ids, context=context)

            depreciation_line_ids = depreciation_lin_obj.search(cr, uid,
                                                                [('state', '=', 'ready'),
                                                                 ('asset_id', '=', move.account_asset_asset_id.id)])
            if depreciation_line_ids:
                raise osv.except_osv(_('Warning!'), _('You have depreciations without posting.'))

            depreciation_line_ids = depreciation_lin_obj.search(cr, uid,
                                                                [('depreciation_date', '=', period_objs[0].date_start),
                                                                 ('asset_id', '=', move.account_asset_asset_id.id)])
            depreciation_objs = depreciation_lin_obj.browse(cr, uid, depreciation_line_ids, context=context)

            if not depreciation_objs:
                raise osv.except_osv(_('Warning !'), _('You do not have depreciation in the period.'))

            if not move.account_asset_asset_id.category_id.account_depreciation_id.id:
                raise osv.except_osv(_('Warning !'), _('You do not have the depreciation account configured.'))

            if not move.account_asset_asset_id.category_id.account_asset_id.id:
                raise osv.except_osv(_('Warning !'), _('You have no assets account configured.'))

            if not move.account_asset_asset_id.category_id.account_inversiones_id.id:
                raise osv.except_osv(_('Warning !'), _('You do not have the state inversion account configured.'))

            remaining_value = depreciation_objs[0].remaining_value

            amount = move.account_asset_asset_id.purchase_value
            value_residual = move.account_asset_asset_id.value_residual

            if not move.account_asset_asset_id.category_id.journal_id:
                raise osv.except_osv(_('Warning !'), _('You can not confirm a move without having configured the journal of assets.'))
            sign = move.account_asset_asset_id.category_id.journal_id.type = 'purchase' and 1 or -1
            asset_name = move.account_asset_asset_id.name
            reference = move.emission_number#move.name
            asset_id = move.account_asset_asset_id.id
            move_vals = {
                'name': asset_name,
                'date': operation_date,
                'ref': reference,
                'narration': move.move_description + ' : ' + asset_name,
                'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                'journal_id': move.account_asset_asset_id.category_id.journal_id.id,
                'df_asset_move_id': move.id,
                'module': 'df_asset',
            }
            move_id = move_obj.create(cr, uid, move_vals, context=context)
            journal_id = move.account_asset_asset_id.category_id.journal_id.id
            partner_id = move.account_asset_asset_id.partner_id.id
            move_line_obj.create(cr, uid, {
                'name': asset_name,
                'ref': reference,
                'move_id': move_id,
                'account_id': move.account_asset_asset_id.category_id.account_asset_id.id,
                'debit': 0.0,
                'credit': amount,
                'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                'journal_id': journal_id,
                'partner_id': partner_id,
                'currency_id': company_currency <> current_currency and current_currency or False,
                'amount_currency': company_currency <> current_currency and - sign * 100 or 0.0,
                'date': operation_date,
                #'analytic_account_id': move.account_asset_asset_id.category_id.account_analytic_id.id
                #'asset_id': move.account_asset_asset_id.id
            }, context=context)
            if amount != value_residual:
                move_line_obj.create(cr, uid, {
                    'name': asset_name,
                    'ref': reference,
                    'move_id': move_id,
                    'account_id': move.account_asset_asset_id.category_id.account_depreciation_id.id,
                    'credit': 0.0,
                    'debit': amount - value_residual,
                    'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                    'journal_id': journal_id,
                    'partner_id': partner_id,
                    'currency_id': company_currency <> current_currency and current_currency or False,
                    'amount_currency': company_currency <> current_currency and sign * 100 or 0.0,
                    #'analytic_account_id': move.asset_move_category_id.property_account_asset.id,
                    'date': operation_date
                    #'asset_id': move.account_asset_asset_id.id
                }, context=context)
            move_line_obj.create(cr, uid, {
                'name': asset_name,
                'ref': reference,
                'move_id': move_id,
                'account_id': move.account_asset_asset_id.category_id.account_inversiones_id.id,
                'credit': 0.0,
                'debit': value_residual,
                'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                'journal_id': journal_id,
                'partner_id': partner_id,
                'currency_id': company_currency <> current_currency and current_currency or False,
                'amount_currency': company_currency <> current_currency and sign * 100 or 0.0,
                #'analytic_account_id': move.asset_move_category_id.property_account_asset.id,
                'date': operation_date
                #'asset_id': move.account_asset_asset_id.id
            }, context=context)

            depreciation_line_ids_del = depreciation_lin_obj.search(cr, uid, [
                ('depreciation_date', '>', period_objs[0].date_start), ('asset_id', '=', asset_id)])
            if depreciation_line_ids_del:
                depreciation_lin_obj.unlink(cr, uid, depreciation_line_ids_del, context=context)

            created_move_ids.append(move_id)
            self.write(cr, uid, move.id, {'last_account_move': move_id}, context=context)
            move_obj.button_validate(cr, uid, [move_id], context)
            asset_obj.move_close(cr, uid, [move.account_asset_asset_id.id],context=context)
        return created_move_ids

    def on_change_operation(self, cr, uid, ids, operation, context=None):
        '''
        Function that modify the code and the group of the selected category.
        @param cr: database cursor
        @param uid: current user id
        @type uid: integer
        @param operation: The identifier of the category of asset movement
        @type operation: integer
        @param context: (optional) context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        @type context: dictionary
        @return: Returns a dictionary with the definition for some fields.
        '''
        val = {'asset_move_category_code': ''}
        res = {'value': {}, 'domain': {}}
        #res = []
        if operation and operation != '-1':
            operation_obj = self.pool.get('df.asset.move.category')
            reception_area_obj = self.pool.get('df.resp.area')
            asset_obj = self.pool.get('account.asset.asset')

            rec = operation_obj.read(cr, uid, [operation])
            #rec_asset = asset_obj.read(cr, uid, [asset])
            if rec:
                res['value']['asset_move_category_code'] = rec[0]['code']
                res['value']['move_group_type'] = rec[0]['groups']
        else:
            res['value']['asset_move_category_code'] = '-1'
        return res

    def cancel_depreciation_move(self, cr, uid, depreciation, context=None):
        '''
        Function that reverts the accounting entry generated by the depreciation \
        of the asset if this is posted.
        @param cr: database cursor
        @param uid: current user id
        @type uid: integer
        @param depreciation: asset depreciation object
        @param context: (optional) context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        @type context: dictionary
        @return: Returns a list with the id of the accounting entry generated.
        @type: list
        '''
        msg_cancel = "Canceling the asset depreciation"
        account_move_obj = self.pool.get('account.move')
        account_move_line_obj = self.pool.get('account.move.line')
        currency_obj = self.pool.get('res.currency')
        if depreciation.asset_id:
            asset_or_module_id = depreciation.asset_id
        else:
            asset_or_module_id = depreciation.asset_module_id
        company_currency = asset_or_module_id.company_id.currency_id.id
        current_currency = asset_or_module_id.currency_id.id
        amount = currency_obj.compute(cr, uid, current_currency, company_currency, depreciation.amount, context=context)
        sign = asset_or_module_id.category_id.journal_id.type = 'purchase' and 1 or -1
        asset_name = asset_or_module_id.name
        reference = depreciation.name
        date = depreciation.depreciation_date
        journal_id= asset_or_module_id.category_id.journal_id.id
        partner_id = asset_or_module_id.partner_id.id
        move_id = []
        if depreciation.move_id.state == 'posted':
            move_vals = {
                'name': asset_name,
                'date': time.strftime('%Y-%m-%d'),
                'ref': reference,
                'narration': _(msg_cancel) + str(depreciation.move_id.name),
                'period_id': depreciation.move_id.period_id.id,
                'journal_id': journal_id,
                'module': 'df_asset'
            }
            move_ = account_move_obj.create(cr, uid, move_vals, context=context)
            for account_move_line in depreciation.move_id.line_id:
                if account_move_line.account_id.id == asset_or_module_id.category_id.account_depreciation_id.id:
                    debit_amount = account_move_line.credit
                    credit_amount = account_move_line.debit
                    account_move_line_obj.create(cr, uid, {
                        'name': asset_name,
                        'ref': reference,
                        'move_id': move_,
                        'account_id': account_move_line.account_id.id,
                        'debit': debit_amount,
                        'credit': credit_amount,
                        'period_id': account_move_line.period_id.id or False,
                        'journal_id': journal_id,
                        'partner_id': partner_id,
                        'currency_id': company_currency <> current_currency and current_currency or False,
                        'amount_currency': company_currency <> current_currency and - sign * 100 or 0.0,
                        'date': time.strftime('%Y-%m-%d')
                    }, context=context)

                if account_move_line.account_id.id == asset_or_module_id.category_id.account_expense_depreciation_id.id:
                    debit_amount = account_move_line.credit
                    credit_amount = account_move_line.debit
                    account_move_line_obj.create(cr, uid, {
                        'name': asset_name,
                        'ref': reference,
                        'move_id': move_,
                        'account_id': account_move_line.account_id.id,
                        'debit': debit_amount,
                        'credit': credit_amount,
                        'period_id': account_move_line.period_id.id or False,
                        'journal_id': journal_id,
                        'partner_id': partner_id,
                        'currency_id': company_currency <> current_currency and current_currency or False,
                        'amount_currency': company_currency <> current_currency and - sign * 100 or 0.0,
                        'date': time.strftime('%Y-%m-%d'),
                        'analytic_account_id': account_move_line.asset_id.area.account_analytic_id.id,
                        'indicator_id': account_move_line.asset_id.category_id.indicator_id.id,
                        'asset_id': account_move_line.asset_id.id
                    }, context=context)
            move_id.append(move_)
        return move_id

    def _change_field(self, cr, uid, move, context=None):
        '''
        Function that changes depending on the movement data in the asset
        @param cr: database cursor
        @param uid: current user id
        @type uid: integer
        @param move: asset move object
        @param context: (optional) context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        @type context: dictionary
        @return: Returns True.
        '''
        asset_obj = self.pool.get('account.asset.asset')
        tect_state_obj = self.pool.get('df.technical.state').browse(cr,uid,move.account_asset_asset_id.old_tec_state,context=context)
        area_obj = self.pool.get('df.resp.area').browse(cr,uid,move.account_asset_asset_id.old_area,context=context)
        receiver_name_obj = self.pool.get('hr.employee').browse(cr,uid,move.account_asset_asset_id.old_receiver_name,context=context)
        company_id_obj = self.pool.get('res.company').browse(cr,uid,move.account_asset_asset_id.old_company_id,context=context)

        if move.asset_move_category_id.groups == 'alta' or move.asset_move_category_id.code in ('10','21','22','23','27'):
            if move.asset_move_category_id.groups == 'alta':
                asset_obj.write(cr, uid, [move.account_asset_asset_id.id], {'depreciation_date': move.account_asset_asset_id.old_depreciation_date}, context=context)

            if move.company_id.id:
                asset_obj.write(cr, uid, [move.account_asset_asset_id.id], {'company_id': company_id_obj.id}, context=context)
                if area_obj and receiver_name_obj:
                    asset_obj.write(cr, uid, [move.account_asset_asset_id.id], {'area': area_obj.id, 'receiver_name': receiver_name_obj.id}, context=context)
                else:
                    asset_obj.write(cr, uid, [move.account_asset_asset_id.id], {'area': None, 'receiver_name': None}, context=context)
            else:
                if area_obj and receiver_name_obj:
                    asset_obj.write(cr, uid, [move.account_asset_asset_id.id], {'area': area_obj.id, 'receiver_name': receiver_name_obj.id}, context=context)
                else:
                    asset_obj.write(cr, uid, [move.account_asset_asset_id.id], {'area': None, 'receiver_name': None}, context=context)

        if tect_state_obj:
            asset_obj.write(cr, uid, [move.account_asset_asset_id.id], {'tec_state': tect_state_obj.id}, context=context)
        else:
            asset_obj.write(cr, uid, [move.account_asset_asset_id.id], {'tec_state': None}, context=context)

        if move.asset_move_category_id.code == '13':
            asset_obj.write(cr, uid, [move.account_asset_asset_id.id], {'purchase_value': move.account_asset_asset_id.old_purchase_value,}, context=context)
            asset_obj.write(cr, uid, [move.account_asset_asset_id.id], {'depreciation_date': move.account_asset_asset_id.old_depreciation_date}, context=context)
        return True

    def cancel(self, cr, uid, ids, context=None):
        '''
        Function that cancels the asset move and removes the records from the \
        history and control asset.
        @param cr: database cursor
        @param uid: current user id
        @type uid: integer
        @param ids: object id or list of object ids
        @param context: (optional) context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        @type context: dictionary
        @return: Returns True.
        @raise Warning: * If the period is closed.
        @raise Warning: * If the accounting entry is posted.
        '''
        if context is None:
            context = {}
        context.update({'move': True})
        move_obj = self.browse(cr, uid, ids, context=context)
        control_obj = self.pool.get('df.asset.control')
        account_move_obj = self.pool.get('account.move')
        period_obj = self.pool.get('account.period')
        history_obj = self.pool.get('account.asset.history')
        asset_id = move_obj[0].account_asset_asset_id.id
        asset_obj = self.pool.get('account.asset.asset')
        depreciation_lin_obj = self.pool.get('account.asset.depreciation.line')
        operation_date = move_obj[0].date
        period_ids = period_obj.find(cr, uid, operation_date, context=context)
        if move_obj[0].state == 'confirmed':
            if period_ids:
                period_objs = period_obj.browse(cr, uid, period_ids, context)
                if period_objs[0].state == 'done':
                    raise osv.except_osv(_('Warning !'), _('You can not generate this operation, because this period is closed.'))

            asset_id = move_obj[0].account_asset_asset_id.id
            period_ids = period_obj.find(cr, uid, move_obj[0].date, context=context)
            period_objs = period_obj.browse(cr, uid, period_ids, context=context)
            depreciation_line_ids = depreciation_lin_obj.search(cr, uid,
                                                                [('depreciation_date', '>=', period_objs[0].date_start),
                                                                 ('asset_id', '=', asset_id),
                                                                 ('move_id', '<>', False)])
            if move_obj[0].account_move_ids:
                date = account_move_obj.perm_read(cr, uid,[move_obj[0].account_move_ids[0].id], context=context)[0]['create_date']
                account_move = move_obj[0].account_move_ids[0]
                for move in move_obj[0].account_move_ids:
                        if account_move_obj.perm_read(cr, uid,[move.id], context=context)[0]['create_date'] > date:
                            date = account_move_obj.perm_read(cr, uid,[move.id], context=context)[0]['create_date']
                            account_move = move
                if account_move.state == 'posted':
                    raise osv.except_osv(_('Warning !'), _('You can not cancel because the movement is settled.'))
                context.update({'delete': 'asset'})
                account_move_obj.unlink(cr,uid,[account_move.id],context=context)
            if move_obj[0].asset_move_category_id.code in('01','19','04','05','06','03','13'):
                if depreciation_line_ids:
                    for depreciation in depreciation_lin_obj.browse(cr, uid, depreciation_line_ids, context=context):
                        dep_movids = self.cancel_depreciation_move(cr, uid, depreciation, context=context)
                        dep_move_id = depreciation.move_id.id
                        depreciation_lin_obj.write(cr, uid, [depreciation.id], {'move_id':False})
                        if not dep_movids:
                            context.update({'delete': 'asset'})
                            account_move_obj.unlink(cr, uid, [dep_move_id], context=context)
                        else:
                            history_id = history_obj.search(cr, uid,[('depreciation_id','=',depreciation.id)])
                            history_obj.unlink(cr, uid, history_id[0], context=context)

            if move_obj[0].asset_move_category_id.code in('10','21','22','23','26','27','09','01','19'):
                control_id = control_obj.search(cr, uid, [('move_id','=',move_obj[0].id)])
                if control_id:
                    control_obj.unlink(cr, uid,control_id[0])
            self._change_field(cr, uid, move_obj[0], context=context)
            if move_obj[0].asset_move_category_id.code not in('10','21','22','23'):
                asset_obj.validate(cr, uid, [asset_id], context=context)
                asset_obj.compute_depreciation_board(cr, uid, [asset_id], context=context)


            ids_move = self.search(cr,uid,[('account_asset_asset_id','=',move_obj[0].account_asset_asset_id.id),('state','=','confirmed'),('asset_move_category_code','!=',move_obj[0].asset_move_category_id.code)])
            if ids_move:
                asset_obj.validate(cr, uid, [move_obj[0].account_asset_asset_id.id], context=context)
            elif move_obj[0].account_asset_asset_id.initial_load_id:
                asset_obj.validate(cr, uid, [move_obj[0].account_asset_asset_id.id], context=context)
            else:
                asset_obj.move_draft(cr, uid, [move_obj[0].account_asset_asset_id.id], context=context)

            predecessor_move_ids = self.search(cr, uid, [('account_asset_asset_id', '=', asset_id),('id','!=', move_obj[0].id),('predecessor_move_id','=', move_obj[0].id)])
            if predecessor_move_ids:
                self.write(cr, uid, predecessor_move_ids, {'revert_move':True}, context=context)
                self.write(cr, uid, move_obj[0].id, {'revert_move':False}, context=context)
            self.write(cr, uid, move_obj[0].id, {'state': 'canceled'}, context=context)
        if not context.get('not_link_asset', False):
            if move_obj[0].state == 'draft'or move_obj[0].state == 'approved':
                context.update({'asset_move': True})
                self.unlink(cr, uid, [move_obj[0].id], context=context)
            # if move_obj[0].asset_move_category_id.groups == 'alta':
            #     asset_id = move_obj[0].account_asset_asset_id.id
            #     asset_obj.unlink(cr, uid, [asset_id], context=context)
        else:
            self.write(cr, uid, move_obj[0].id, {'state': 'canceled'}, context=context)
        return True

    def revert(self, cr, uid, ids, context=None):
        '''
        Function that cancels the active movement, reverts the accounting entry generated \
        if this posted and removes the records from the history and control asset.
        @param cr: database cursor
        @param uid: current user id
        @type uid: integer
        @param ids: object id or list of object ids
        @param context: (optional) context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        @type context: dictionary
        @return: Returns the move id.
        @type: integer
        @raise Warning: * If the period is closed.
        @raise Warning: * If the accounting entry is not posted.
        '''
        context.update({'move': True})
        asset_obj = self.pool.get('account.asset.asset')
        asset_module_obj = self.pool.get('df.asset.module')
        control_obj = self.pool.get('df.asset.control')
        period_obj = self.pool.get('account.period')
        history_obj = self.pool.get('account.asset.history')
        account_move_obj = self.pool.get('account.move')
        account_move_line_obj = self.pool.get('account.move.line')
        depreciation_lin_obj = self.pool.get('account.asset.depreciation.line')
        currency_obj = self.pool.get('res.currency')
        move_obj = self.browse(cr, uid, ids, context=context)
        operation_date = move_obj[0].date
        period_ids = period_obj.find(cr, uid, operation_date, context=context)
        if period_ids:
            period_objs = period_obj.browse(cr, uid, period_ids, context)
            if period_objs[0].state == 'done':
                raise osv.except_osv(_('Warning !'), _('You can not generate this operation, because this period is closed.'))

        asset_id = move_obj[0].account_asset_asset_id.id
        period_ids = period_obj.find(cr, uid, move_obj[0].date, context=context)
        period_objs = period_obj.browse(cr, uid, period_ids, context=context)
        depreciation_line_ids = depreciation_lin_obj.search(cr, uid,
                                                            [('depreciation_date', '>=', period_objs[0].date_start),
                                                             ('asset_id', '=', asset_id),
                                                             ('move_id', '<>', False)])
        operation_date = time.strftime('%Y-%m-%d')
        asset_name = move_obj[0].account_asset_asset_id.name
        reference = move_obj[0].account_asset_asset_id.code
        journal_id = move_obj[0].account_asset_asset_id.category_id.journal_id.id
        partner_id = move_obj[0].account_asset_asset_id.partner_id.id
        company_currency = move_obj[0].account_asset_asset_id.company_id.currency_id.id
        current_currency = move_obj[0].account_asset_asset_id.currency_id.id
        sign = move_obj[0].account_asset_asset_id.category_id.journal_id.type = 'purchase' and 1 or -1

        period_ids = period_obj.find(cr, uid, operation_date, context=context)
        period_object = period_obj.browse(cr, uid, period_ids, context=context)
        period_objs = period_obj.browse(cr, uid, period_ids, context=context)
        def cancel_move(account_move):
            msg_cancel = "Canceling the journal entries "
            move_id = []
            if account_move:
                move_vals = {
                    'name': asset_name,
                    'date': operation_date,
                    'ref': reference,
                    'narration': _(msg_cancel) + str(account_move.name),
                    'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                    'journal_id': journal_id,
                    'df_asset_move_id': move_obj[0].id,
                    'module': 'df_asset'
                }
                move_ = account_move_obj.create(cr, uid, move_vals, context=context)
                for account_move_line in account_move.line_id:
                    debit_amount = account_move_line.credit
                    credit_amount = account_move_line.debit
                    account_move_line_obj.create(cr, uid, {
                        'name': asset_name,
                        'ref': reference,
                        'move_id': move_,
                        'account_id': account_move_line.account_id.id,
                        'debit': debit_amount,
                        'credit': credit_amount,
                        'period_id': [period_id for period_id in period_object if not period_id.special][0].id or False,
                        'journal_id': journal_id,
                        'partner_id': partner_id,
                        'currency_id': company_currency <> current_currency and current_currency or False,
                        'amount_currency': company_currency <> current_currency and - sign * 100 or 0.0,
                        'date': operation_date
                    }, context=context)
                move_id.append(move_)

            return [move_id]

        movids = []
        if move_obj[0].asset_move_category_id.code in('07','01','19','09','11','12','13','16','17','18','04','05','06','03','20'):
            date = account_move_obj.perm_read(cr, uid,[move_obj[0].account_move_ids[0].id], context=context)[0]['create_date']
            account_move = move_obj[0].account_move_ids[0]
            for move in move_obj[0].account_move_ids:
                if account_move_obj.perm_read(cr, uid,[move.id], context=context)[0]['create_date'] > date:
                    date = account_move_obj.perm_read(cr, uid,[move.id], context=context)[0]['create_date']
                    account_move = move
            if account_move.state != 'posted':
                raise osv.except_osv(_('Warning !'), _('Not settled the accounting entry belonging to this movement.'))
            else:
                history_id = history_obj.search(cr, uid,[('move_id','=',move_obj[0].id)])
                if history_id:
                    history_obj.unlink(cr, uid, history_id[0], context=context)
            movids = cancel_move(account_move)
        if move_obj[0].asset_move_category_id.code in('01', '19', '04', '05', '06', '03', '13'):
            if depreciation_line_ids:
                for depreciation in depreciation_lin_obj.browse(cr, uid, depreciation_line_ids, context=context):
                    dep_movids = self.cancel_depreciation_move(cr, uid, depreciation, context=context)
                    dep_move_id = depreciation.move_id.id
                    depreciation_lin_obj.write(cr, uid, [depreciation.id], {'move_id':False})
                    if not dep_movids:
                        account_move_obj.unlink(cr, uid, [dep_move_id], context=context)
                    else:
                        history_id = history_obj.search(cr, uid,[('depreciation_id','=',depreciation.id)])
                        if history_id:
                            history_obj.unlink(cr, uid, history_id[0], context=context)

        if move_obj[0].asset_move_category_id.code in('10', '21', '22', '23', '26', '27' ,'09', '01', '19'):
            control_id = control_obj.search(cr, uid, [('move_id','=',move_obj[0].id)])
            if control_id:
                control_obj.unlink(cr, uid, control_id[0])

        asset_id = move_obj[0].account_asset_asset_id.id
        asset = asset_obj.browse(cr, uid, asset_id, context=context)
        self._change_field(cr, uid, move_obj[0], context=context)
        if movids:
            asset_obj.compute_depreciation_board(cr, uid, [asset_id], context=context)

        ids_move = self.search(cr,uid,[('account_asset_asset_id','=',move_obj[0].account_asset_asset_id.id),('state','=','confirmed'),('asset_move_category_code','!=',move_obj[0].asset_move_category_id.code)])
        if ids_move:
            asset_obj.validate(cr, uid, [move_obj[0].account_asset_asset_id.id], context=context)
        elif move_obj[0].account_asset_asset_id.initial_load_id:
            asset_obj.validate(cr, uid, [move_obj[0].account_asset_asset_id.id], context=context)
        else:
            asset_obj.move_draft(cr, uid, [move_obj[0].account_asset_asset_id.id], context=context)
        predecessor_move_ids = self.search(cr, uid, [('account_asset_asset_id', '=', asset_id),('id','!=', move_obj[0].id),('predecessor_move_id','=', move_obj[0].id)])
        if predecessor_move_ids:
            self.write(cr, uid, predecessor_move_ids, {'revert_move':True}, context=context)
            self.write(cr, uid, move_obj[0].id, {'revert_move':False}, context=context)
        self.write(cr, uid, move_obj[0].id, {'state': 'canceled','last_account_move':False}, context=context)

        # if move_obj[0].account_asset_asset_id.asset_module_id:
        #     module = asset_module_obj.browse(cr, uid, move_obj[0].account_asset_asset_id.asset_module_id.id, context=context)
        #     if move_obj[0].asset_move_category_id.groups == 'baja':
        #         if module.state == 'open':
        #             if module.low_amount != 0:#no se si esta en la pregunta correcta
        #                 raise osv.except_osv(_('Warning !'), _('Ya el activo fue sustituido'))
        #             else:
        #                 asset_module_obj.write(cr, uid, predecessor_move_ids,
        #                                       {'purchase_value':module.purchase_value + move_obj[0].account_asset_asset_id.purchase_value}, context=context)
        #     if move_obj[0].asset_move_category_id.groups == 'alta':
        #         if module.state == 'open':
        #             asset_module_obj.write(cr, uid, predecessor_move_ids, {'state': 'draft'}, context=context)
        #         asset_module_obj.write(cr, uid, predecessor_move_ids, {'purchase_value':module.purchase_value - move_obj[0].account_asset_asset_id.purchase_value}, context=context)
        #     depreciation_module_line_ids = depreciation_lin_obj.search(cr, uid,
        #                                                         [('depreciation_date', '>=', period_objs[0].date_start),
        #                                                          ('asset_module_id', '=', module.id),
        #                                                          ('state', '=', 'posted')])
        #     for depreciation_module in depreciation_lin_obj.browse(cr, uid, depreciation_module_line_ids, context=context):
        #         dep_module_movids = self.cancel_depreciation_move(cr, uid, depreciation_module, context=context)
        #     asset_module_obj.compute_depreciation_board(cr, uid, [module.id], context=context)


        return move_obj[0].id

    def confirm(self, cr, uid, ids, context=None):
        '''
        Function confirming asset movement, generates a seat in \
        accounting and records the movement in the asset control
        @param cr: database cursor
        @param uid: current user id
        @type uid: integer
        @param ids: object id or list of object ids
        @param context: (optional) context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        @type context: dictionary
        @return: Returns the move id.
        @type: integer
        @raise Warning: * If the module is composed of a single asset.
        @raise Warning: * If there are required fields without introducing.
        @raise Warning: * If the asset is not located in the same area of the module.
        @raise Warning: * If the period is closed.
        '''
        move_obj = self.browse(cr, uid, ids, context=context)
        self.validate_create_move_rules(cr, uid, ids, context=context)
        if move_obj[0].account_asset_asset_id:
            asset_obj = self.pool.get('account.asset.asset')
            asset_module_obj = self.pool.get('df.asset.module')
            history_obj = self.pool.get('account.asset.history')
            control_obj = self.pool.get('df.asset.control')
            period_obj = self.pool.get('account.period')
            asset_obj._check_asset_principal_data(cr, uid, [move_obj[0].account_asset_asset_id.id], context)
            if move_obj[0].account_asset_asset_id.asset_module_id:
                cant = len(move_obj[0].account_asset_asset_id.asset_module_id.account_asset_asset_ids)
                if not cant > 1:
                    raise osv.except_osv(_('Warning !'), _('The module should be composed of more than one asset.'))
            operation_date = move_obj[0].date
            if move_obj[0].asset_move_category_id.code in('01','03','04','10','11','23','19','27'):
                if not move_obj[0].reception_area.id or not move_obj[0].receiver_name.id:
                    raise osv.except_osv(_('Warning !'), _('There are required fields unfilled.'))
            if move_obj[0].account_asset_asset_id.asset_module_id and move_obj[0].asset_move_category_id.code not in ('28','29'):
                if move_obj[0].reception_area.id != move_obj[0].account_asset_asset_id.area.id:
                    raise osv.except_osv(_('Warning !'), _('All assets components of a module must be located in the same area.'))
            period_ids = period_obj.find(cr, uid, operation_date, context=context)

            if period_ids:
                period_objs = period_obj.browse(cr, uid, period_ids, context)
                if period_objs[0].state == 'done':
                    raise osv.except_osv(_('Warning !'), _('You can not generate this operation, because this period is closed.'))
            context.update({'move': True})
            movids = []
            if move_obj[0].asset_move_category_id.code == '07':
                movids = self.operation_sale(cr, uid, ids, context=context)
            if move_obj[0].asset_move_category_id.code == '01':
                movids = self.operation_purchase(cr, uid, ids, context=context)
            if move_obj[0].asset_move_category_id.code == '19':
                movids = self.operation_high_restructuring(cr, uid, ids, context=context)
            if move_obj[0].asset_move_category_id.code == '09':
                movids = self.operation_fall(cr, uid, ids, context=context)
            if move_obj[0].asset_move_category_id.code == '11':
                movids = self.operation_transfer_receive(cr, uid, ids, context=context)
            if move_obj[0].asset_move_category_id.code == '12':
                movids = self.operation_transfer_send(cr, uid, ids, context=context)
            if move_obj[0].asset_move_category_id.code == '13':
                movids = self.operation_valuation(cr, uid, ids, context=context)
            if move_obj[0].asset_move_category_id.code == '16':
                movids = self.operation_adjust_falt(cr, uid, ids, context=context)
            if move_obj[0].asset_move_category_id.code == '17':
                movids = self.operation_adjust_ruination(cr, uid, ids, context=context)
            if move_obj[0].asset_move_category_id.code == '18':
                movids = self.operation_adjust_remaining(cr, uid, ids, context=context)
            if move_obj[0].asset_move_category_id.code == '04':
                movids = self.operation_donationre(cr, uid, ids, context=context)
            if move_obj[0].asset_move_category_id.code == '05':
                movids = self.operation_donationee(cr, uid, ids, context=context)
            if move_obj[0].asset_move_category_id.code == '06':
                movids = self.operation_donationen(cr, uid, ids, context=context)
            if move_obj[0].asset_move_category_id.code == '03':
                movids = self.operation_donationrn(cr, uid, ids, context=context)
            if move_obj[0].asset_move_category_id.code == '20':
                movids = self.operation_lower_restructuring(cr, uid, ids, context=context)
            if move_obj[0].asset_move_category_id.code == '28':
                movids = self.operation_high_link_module(cr, uid, ids, context=context)
            if move_obj[0].asset_move_category_id.code == '29':
                movids = self.operation_fall_link_module(cr, uid, ids, context=context)

            if move_obj[0].asset_move_category_id.code in ('10','21','22','23','26','27','01','19','09'):
                responsible = False
                area = False
                if move_obj[0].reception_area:
                    area = move_obj[0].reception_area.id
                    if move_obj[0].reception_area.responsible:
                        responsible = move_obj[0].reception_area.responsible.id
                control_vals = {
                    'asset_id': move_obj[0].account_asset_asset_id.id,
                    'move_id': move_obj[0].id,
                    'asset_move_type_id': move_obj[0].asset_move_category_id.id,
                    'area_id': area,
                    'responsible': responsible,
                    'purchase_value': move_obj[0].account_asset_asset_id.purchase_value,
                    'inventory_number': move_obj[0].account_asset_asset_id.inventory_number,
                    'company_id': move_obj[0].company_id.id or False,
                    'date': datetime.now(),
                    'description': move_obj[0].account_asset_asset_id.note,
                    'discharge_date': move_obj[0].account_asset_asset_id.purchase_date,
                    'close_date': move_obj[0].account_asset_asset_id.close_date or False,
                    'who_elaborate_model': move_obj[0].who_elaborate_model,
                    'who_approve_model': move_obj[0].who_approve_model.id,
                    'tec_state': move_obj[0].tec_state.id
                }
                control_obj.create(cr, uid, control_vals, context=context)

                if move_obj[0].asset_move_category_id.code == '23':
                    asset_obj.move_idler(cr, uid, [move_obj[0].account_asset_asset_id.id], context=context)
                if move_obj[0].asset_move_category_id.code == '27':
                    asset_obj.validate(cr, uid, [move_obj[0].account_asset_asset_id.id], context=context)
                if move_obj[0].asset_move_category_id.code == '21':
                    asset_obj.write(cr, uid, [move_obj[0].account_asset_asset_id.id], {'rented_asset': True}, context=context)
                if move_obj[0].asset_move_category_id.code == '22':
                    asset_obj.write(cr, uid, [move_obj[0].account_asset_asset_id.id], {'asset_repair': True}, context=context)


            asset_id = move_obj[0].account_asset_asset_id.id
            asset = asset_obj.browse(cr, uid, asset_id, context=context)
            asset_obj.write(cr, uid, [move_obj[0].account_asset_asset_id.id], {'old_tec_state': move_obj[0].account_asset_asset_id.tec_state.id}, context=context)
            asset_obj.write(cr, uid, [move_obj[0].account_asset_asset_id.id], {'tec_state': move_obj[0].tec_state.id}, context=context)
            if move_obj[0].asset_move_category_id.groups == 'alta' or move_obj[0].asset_move_category_id.code in ('10','12','23'):

                period_ids = period_obj.find(cr, uid, move_obj[0].depreciation_date, context=context)
                period_objs = period_obj.browse(cr, uid, period_ids, context)
                depr_date = period_objs[0].date_start
                if move_obj[0].asset_move_category_id.groups == 'alta':
                    asset_obj.write(cr, uid, [move_obj[0].account_asset_asset_id.id],
                                    {'old_depreciation_date': move_obj[0].account_asset_asset_id.depreciation_date}, context=context)
                    if move_obj[0].asset_move_category_id.code in ('19','11'):
                        method_end = asset_obj.method_end(cr, uid, move_obj[0].depreciation_date, move_obj[0].account_asset_asset_id.depreciation_tax,
                                                      move_obj[0].account_asset_asset_id.purchase_value, move_obj[0].accumulated_depreciation_amount)
                        asset_obj.write(cr, uid, [move_obj[0].account_asset_asset_id.id],
                                    {'depreciation_date': move_obj[0].depreciation_date,'method_end':method_end}, context=context)
                        asset_obj.validate(cr, uid, [asset_id], context=context)
                        asset_obj.compute_depreciation_board(cr, uid, [asset_id],
                                                             move_obj[0].account_asset_asset_id.purchase_value - move_obj[0].accumulated_depreciation_amount, context=context)

                    else:
                        method_end = asset_obj.method_end(cr,uid,move_obj[0].depreciation_date,move_obj[0].account_asset_asset_id.depreciation_tax,
                                                      move_obj[0].account_asset_asset_id.purchase_value)
                        asset_obj.write(cr, uid, [move_obj[0].account_asset_asset_id.id],
                                    {'depreciation_date': move_obj[0].depreciation_date,'method_end':method_end}, context=context)
                        asset_obj.validate(cr, uid, [asset_id], context=context)
                        asset_obj.compute_depreciation_board(cr, uid, [asset_id], context=context)

                #asset.validate()
                asset_write_data_old = {}
                asset_write_data = {}
                if move_obj[0].company_id.id:
                    asset_write_data_old = {'old_company_id': move_obj[0].account_asset_asset_id.company_id.id}
                    asset_write_data = {'company_id': move_obj[0].company_id.id}
                if move_obj[0].reception_area:
                    asset_write_data_old['old_area'] = move_obj[0].account_asset_asset_id.area.id
                    asset_write_data_old['old_receiver_name'] = move_obj[0].account_asset_asset_id.receiver_name.id
                    asset_write_data['area'] = move_obj[0].reception_area.id
                    asset_write_data['receiver_name'] = move_obj[0].receiver_name.id

                asset_obj.write(cr, uid, [move_obj[0].account_asset_asset_id.id], asset_write_data_old, context=context)
                asset_obj.write(cr, uid, [move_obj[0].account_asset_asset_id.id], asset_write_data, context=context)
            operation_code = move_obj[0].asset_move_category_id.code
            a = time.strftime('%Y-%m-%d %H:%M:%S')
            b= datetime.now().strftime('%Y-%m-%d')
            if movids:
                self.write(cr, uid, move_obj[0].id, {'state': 'confirmed'}, context=context)
        # elif move_obj[0].asset_module_id:
        #     self.confirm_module(cr, uid, ids, move_obj, context)
        if move_obj[0].asset_move_category_id.groups == 'alta' and move_obj[0].account_asset_asset_id.asset_module_id:
            if not move_obj[0].account_asset_asset_id.bigger_permanence and \
            move_obj[0].account_asset_asset_id.asset_module_id.state != 'open' and not move_obj[0].account_asset_asset_id.asset_module_id.open_asset_is:
                raise osv.except_osv(_('Warning !'), _('Must first confirm the movement of high of the asset with greater permanence of the module.'))
            self.write(cr, uid, move_obj[0].id, {'state': 'confirmed'}, context=context)
            asset_module_obj.validate_module_asset_confirm(cr, uid, move_obj[0].account_asset_asset_id.asset_module_id.id, asset_id,move_obj[0].reception_date, context)
        else:
            self.write(cr, uid, move_obj[0].id, {'state': 'confirmed'}, context=context)
        if move_obj[0].asset_move_category_id.groups == 'baja' and move_obj[0].account_asset_asset_id.asset_module_id:
            asset_module_obj.validate_module_asset_unlink(cr, uid, move_obj[0].account_asset_asset_id.asset_module_id.id, asset_id, move_obj[0].date, context)
        return move_obj[0].id

    def confirm_module(self, cr, uid, ids, move_obj, context=None):
        asset_obj = self.pool.get('account.asset.asset')
        asset_module_obj = self.pool.get('df.asset.module')
        history_obj = self.pool.get('account.asset.history')
        control_obj = self.pool.get('df.asset.control')
        period_obj = self.pool.get('account.period')
        #asset_obj._check_asset_principal_data(cr, uid, [move_obj[0].account_asset_asset_id.id], context)
        operation_date = move_obj[0].date
        if move_obj[0].asset_move_category_id.code in('01','10','11','12','23','19','27'):
            if not move_obj[0].reception_area.id or not move_obj[0].receiver_name.id:
                raise osv.except_osv(_('Warning !'), _('There are required fields unfilled.'))
        period_ids = period_obj.find(cr, uid, operation_date, context=context)

        if period_ids:
            period_objs = period_obj.browse(cr, uid, period_ids, context)
            if period_objs[0].state == 'done':
                raise osv.except_osv(_('Warning !'), _('You can not generate this operation, because this period is closed.'))

        context.update({'move': True})
        movids = []
        if move_obj[0].asset_move_category_id.code == '07':
            movids = self.operation_sale_module(cr, uid, ids, context=context)
        if move_obj[0].asset_move_category_id.code == '01':
            movids = self.operation_purchase_module(cr, uid, ids, context=context)
        if move_obj[0].asset_move_category_id.code == '19':
            movids = self.operation_high_restructuring_module(cr, uid, ids, context=context)
        if move_obj[0].asset_move_category_id.code == '09':
            movids = self.operation_fall_module(cr, uid, ids, context=context)
        if move_obj[0].asset_move_category_id.code == '11':
            movids = self.operation_transfer_receive_module(cr, uid, ids, context=context)
        if move_obj[0].asset_move_category_id.code == '12':
            movids = self.operation_transfer_send_module(cr, uid, ids, context=context)
        if move_obj[0].asset_move_category_id.code == '13':
            movids = self.operation_valuation_module(cr, uid, ids, context=context)
        if move_obj[0].asset_move_category_id.code == '16':
            movids = self.operation_adjust_falt_module(cr, uid, ids, context=context)
        if move_obj[0].asset_move_category_id.code == '17':
            movids = self.operation_adjust_ruination_module(cr, uid, ids, context=context)
        if move_obj[0].asset_move_category_id.code == '18':
            movids = self.operation_adjust_remaining_module(cr, uid, ids, context=context)
        if move_obj[0].asset_move_category_id.code == '04':
            movids = self.operation_donationre_module(cr, uid, ids, context=context)
        if move_obj[0].asset_move_category_id.code == '05':
            movids = self.operation_donationee_module(cr, uid, ids, context=context)
        if move_obj[0].asset_move_category_id.code == '06':
            movids = self.operation_donationrn_module(cr, uid, ids, context=context)
        if move_obj[0].asset_move_category_id.code == '03':
            movids = self.operation_donationen_module(cr, uid, ids, context=context)
        if move_obj[0].asset_move_category_id.code == '20':
            movids = self.operation_lower_restructuring_module(cr, uid, ids, context=context)

        if move_obj[0].asset_move_category_id.code in ('10','21','22','23','26','27','01','19','09'):
            responsible = False
            area = False
            if move_obj[0].reception_area:
                area = move_obj[0].reception_area.id
                if move_obj[0].reception_area.responsible:
                    responsible = move_obj[0].reception_area.responsible.id
            control_vals = {
                'asset_module_id': move_obj[0].asset_module_id.id,
                'move_id': move_obj[0].id,
                'asset_move_type_id': move_obj[0].asset_move_category_id.id,
                'area_id': area,
                'responsible': responsible,
                'purchase_value': move_obj[0].asset_module_id.purchase_value,
                'inventory_number': move_obj[0].asset_module_id.inventory_number,
                'company_id': move_obj[0].company_id.id or False,
                'date': datetime.now(),
                'description': move_obj[0].asset_module_id.note,
                'discharge_date': move_obj[0].asset_module_id.purchase_date,
                'close_date': move_obj[0].asset_module_id.close_date or False,
                'who_elaborate_model': move_obj[0].who_elaborate_model,
                'who_approve_model': move_obj[0].who_approve_model.id,
                'tec_state': move_obj[0].tec_state.id
            }
            control_obj.create(cr, uid, control_vals, context=context)

            if move_obj[0].asset_move_category_id.code == '23':
                asset_module_obj.move_idler(cr, uid, [move_obj[0].asset_module_id.id], context=context)
            # if move_obj[0].asset_move_category_id.code == '27':
            #     asset_module_obj.validate(cr, uid, [move_obj[0].asset_module_id.id], context=context)


        asset_module_id = move_obj[0].asset_module_id.id
        asset = asset_obj.browse(cr, uid, asset_module_id, context=context)
        asset_module_obj.write(cr, uid, [move_obj[0].asset_module_id.id], {'old_tec_state': move_obj[0].asset_module_id.tec_state.id}, context=context)
        asset_module_obj.write(cr, uid, [move_obj[0].asset_module_id.id], {'tec_state': move_obj[0].tec_state.id}, context=context)
        if move_obj[0].asset_move_category_id.groups == 'alta' or move_obj[0].asset_move_category_id.code in ('10','12','21','22','23'):

            period_ids = period_obj.find(cr, uid, move_obj[0].depreciation_date, context=context)
            period_objs = period_obj.browse(cr, uid, period_ids, context)
            depr_date = period_objs[0].date_start
            if move_obj[0].asset_move_category_id.groups == 'alta':
                asset_module_obj.write(cr, uid, [move_obj[0].asset_module_id.id],
                                {'old_depreciation_date': move_obj[0].asset_module_id.depreciation_date}, context=context)
                method_end = asset_obj.method_end(cr, uid, move_obj[0].depreciation_date, move_obj[0].asset_module_id.depreciation_tax, move_obj[0].asset_module_id.purchase_value)
                asset_module_obj.write(cr, uid, [move_obj[0].asset_module_id.id],
                                {'depreciation_date': move_obj[0].depreciation_date,'method_end':method_end}, context=context)
                #asset_obj.validate(cr, uid, [asset_module_id], context=context)
                asset_module_obj.compute_depreciation_board(cr, uid, [asset_module_id], context=context)

            #asset.validate()
            if move_obj[0].company_id.id:
                asset_module_write_data_old = {'old_area': move_obj[0].asset_module_id.area.id, 'old_receiver_name': move_obj[0].asset_module_id.receiver_name.id,
                                        'old_company_id': move_obj[0].asset_module_id.company_id.id}
                asset_module_write_data = {'area': move_obj[0].reception_area.id, 'receiver_name': move_obj[0].receiver_name.id,
                                    'company_id': move_obj[0].company_id.id}
            else:
                asset_module_write_data_old = {'old_area': move_obj[0].asset_module_id.area.id, 'old_receiver_name': move_obj[0].asset_module_id.receiver_name.id}
                asset_module_write_data = {'area': move_obj[0].reception_area.id, 'receiver_name': move_obj[0].receiver_name.id}

            asset_module_obj.write(cr, uid, [move_obj[0].asset_module_id.id], asset_module_write_data_old, context=context)
            asset_module_obj.write(cr, uid, [move_obj[0].asset_module_id.id], asset_module_write_data, context=context)
        asset_module_obj.inventory_number(cr, uid, move_obj[0].asset_module_id.id, context=context)
        for asset in move_obj[0].asset_module_id.account_asset_asset_ids:
            asset_obj.validate(cr, uid, [asset.id], context=context)
        asset_module_obj.write(cr, uid, move_obj[0].asset_module_id.id, {'state': 'open'}, context=context)
        if movids:
            self.write(cr, uid, move_obj[0].id, {'state': 'confirmed','last_account_move':movids[0]}, context=context)
        return move_obj

    def draft(self, cr, uid, ids, context=None):
        '''
        Function that changes the state of the asset and move to draft
        @param cr: database cursor
        @param uid: current user id
        @type uid: integer
        @param ids: object id or list of object ids
        @param context: (optional) context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        @type context: dictionary
        @return: Returns the function 'write' with the new state.
        '''
        asset_obj = self.pool.get('account.asset.asset')
        move_obj = self.browse(cr, uid, ids, context=context)
        asset_id = move_obj[0].account_asset_asset_id.id
        asset_obj.move_draft(cr, uid, [asset_id], context=context)
        return self.write(cr, uid, ids, {'state': 'draft'}, context=context)

    def find_module_move(self, cr, uid, module_move_ids, move_obj, context=None):
        for move in self.browse(cr, uid, module_move_ids, context=context):
            if move_obj.asset_move_category_id.groups == 'alta' and move.asset_move_category_id.groups == 'alta':
                raise osv.except_osv(_('Warning !'), _('You can not make more than one move high the same asset.'))
            if move_obj.asset_move_category_id.groups == 'baja' and move.asset_move_category_id.groups == 'baja':
                raise osv.except_osv(_('Warning !'), _('You can not make more than one move low the same asset.'))

    def approve(self, cr, uid, ids, context=None):
        '''
        Function that validates some asset movement data before approve it
        @param cr: database cursor
        @param uid: current user id
        @type uid: integer
        @param ids: object id or list of object ids
        @param context: (optional) context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        @type context: dictionary
        @return: Returns the function 'write' with the new state.
        @raise Warning: * If the initial load is not closed.
        @raise Warning: * If the asset has more than one high move.
        @raise Warning: * If the asset has more of a one low move.
        @raise Warning: * If there are required fields without introducing.
        '''
        asset_obj = self.pool.get('account.asset.asset')
        move_ids = []
        module_move_ids = []
        if isinstance(ids,(int,long)):
            move_obj = self.browse(cr, uid, ids, context=context)
        else:
            move_obj = self.browse(cr, uid, ids[0], context=context)
        if not move_obj.company_id.asset_opening_done:
            raise osv.except_osv(_('Warning !'), _('You can not perform any operation before closing the initial loading of assets.'))
        if move_obj.account_asset_asset_id:
            move_ids = self.search(cr, uid, [('account_asset_asset_id','=',move_obj.account_asset_asset_id.id),('state','=','approved')], context=context)
        if move_obj.asset_module_id:
            module_move_ids = self.search(cr, uid, [('asset_module_id','=',move_obj.asset_module_id.id),('state','=','approved')], context=context)
        if move_ids:
            for move in self.browse(cr, uid, move_ids, context=context):
                if move_obj.asset_move_category_id.groups == 'alta' and move.asset_move_category_id.groups == 'alta':
                    raise osv.except_osv(_('Warning !'), _('You can not make more than one move high the same asset.'))
                if move_obj.asset_move_category_id.groups == 'baja' and move.asset_move_category_id.groups == 'baja':
                    raise osv.except_osv(_('Warning !'), _('You can not make more than one move low the same asset.'))
        elif module_move_ids:
            self.find_module_move(cr, uid, module_move_ids, move_obj, context)
        if not move_obj.is_linking_module:
            if move_obj.asset_move_category_id.code in('10','11','12','21'):
              if not move_obj.technical_id.id and not move_obj.technical_external:
                    raise osv.except_osv(_('Warning !'), _('There are required fields unfilled.'))
        if move_obj.account_asset_asset_id:
            asset_obj._check_asset_principal_data(cr, uid, [move_obj.account_asset_asset_id.id], context)
        return self.write(cr, uid, move_obj.id, {'state': 'approved'}, context=context)

    def _consecutive_number(self, cr, uid, ids, context=None):
        model_number = self.pool.get('df.model.number')
        model_number_id = model_number.search(cr, uid, [])
        if model_number_id:
            valor_model_number = model_number.read(cr, uid, [model_number_id[0]], context=context)
            v = model_number.on_change_num(cr, uid, ids, valor_model_number[0]['name'])
            v2 = v['value']['valor']
        else:
            v2 = 1
        return v2

    def on_change_asset(self, cr, uid, ids, asset, context=None):
        '''
        Function that controls changes in assets and changes movement data from this.
        @param cr: database cursor
        @param uid: current user id
        @type uid: integer
        @param asset: asset id
        @type asset: integer
        @param context: (optional) context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        @type context: dictionary
        @return: Returns a dictionary with the definition for some fields.
        '''
        res = {'value': {}, 'domain': {}}
        asset_move_category = self.pool.get('df.asset.move.category')
        move_obj = self.pool.get('df.asset.move')
        asset_obj = self.pool.get('account.asset.asset')
        asset_module_obj = self.pool.get('df.asset.module')

        val = {'company': '',
               'company_id': '',
               'company_code': '',
               'address': '',
               #'inventory_number': '',
               'description': '',
               'area': '', }
        res['value']['asset_move_category_code'] = '-1'
        if asset:
            rec = asset_obj.read(cr, uid, [asset])
        if rec:
            res['value']['description'] = rec[0]['note']
            res['value']['company_id'] = rec[0]['company_id']
            #val['description'] = rec[0]['note']
            asset_company_id = self.pool.get('res.company')
            calle = ''
            numero = ''
            entre_calle1 = ''
            entre_calle2 = ''
            provincia = ''
            municipio = ''
            pais = ''

            company_code = asset_company_id.browse(cr, uid, rec[0]['company_id'][0], context=context)
            res['value']['company'] = company_code.name
            res['value']['company_code'] = company_code.code

            if company_code.street != False:
                calle = str(company_code.street)
            if company_code.number != False:
                numero = str(', #') + str(company_code.number)
            if company_code.street2 != False:
                entre_calle1 = str(', entre ') + str(company_code.street2)
            if company_code.street3 != False:
                entre_calle2 = str(' y ') + str(company_code.street3)
            if company_code.municipality_id.id != False and company_code.street != False:
                municipio = str(', ') + str(company_code.municipality_id.name) + str(', ')
            elif company_code.municipality_id.id != False and company_code.street == False:
                municipio = str(company_code.municipality_id.name) + str(', ')
            if company_code.state_id.id != False:
                provincia = str(company_code.state_id.name) + str(', ')
            if company_code.country_id.id != False:
                pais = str(company_code.country_id.name)

            val['address'] = calle + numero + entre_calle1 + entre_calle2 + municipio + provincia + pais
            res['value']['address'] = calle + numero + entre_calle1 + entre_calle2 + municipio + provincia + pais
            asset_area = self.pool.get('df.resp.area')
            res['value']['asset_move_category_id'] = False
            res['value']['move_group_type'] = False
            res['value']['sale_amount'] = False
            res['value']['valuation_amount'] = False
            res['value']['accumulated_depreciation_amount'] = False
            res['value']['asset_move_category_code'] = '-1'
            res['value']['area'] = False
            if rec[0]['area']:
                area_name = asset_area.read(cr, uid, [rec[0]['area'][0]])
                res['value']['area'] = area_name[0]['name']

            asset_move_ids = self.search(cr, uid,
                                         [('account_asset_asset_id', '=', asset), ('state', '=', 'confirmed')])

            # if rec[0]['asset_module_id']:
            #     if rec[0]['area'][0]:
            #         res['value']['reception_area'] = rec[0]['area'][0]

            category_list = [('-1', '')]
            category_list_aux = []
            category_id = []
            if rec[0]['state'] == 'idler':
                category_ids = asset_move_category.search(cr, uid, [('code', '=', '27')])
                for cat_id in category_ids:
                    name_cat = asset_move_category.read(cr, uid, cat_id, ['name'], context)['name']
                    category_list.append((cat_id, name_cat))
                    category_list_aux.append(cat_id)

                res['value']['asset_move_category_id'] = category_list
                res['value']['move_category_domain'] = category_list_aux
            if rec[0]['state'] == 'draft' and rec[0]['product_id']:
                category_ids = asset_move_category.search(cr, uid, [('code', '=', '01')])
                for cat_id in category_ids:
                    name_cat = asset_move_category.read(cr, uid, cat_id, ['name'], context)['name']
                    category_list.append((cat_id, name_cat))
                    category_list_aux.append(cat_id)

                res['value']['asset_move_category_id'] = category_list
                res['value']['move_category_domain'] = category_list_aux
            #elif rec[0]['state'] == 'open' and rec[0]['asset_module_id']:
            #    category_ids = asset_move_category.search(cr, uid, [('groups', '=', 'baja'),
            #                                                        ('code', 'not in', ('24','26','27'))])
            #    if category_ids:
            #        for category in category_ids:
            #         category_id.append(category)
            #    for cat_id in category_ids:
            #        name_cat = asset_move_category.read(cr, uid, cat_id, ['name'], context)['name']
            #        category_list.append((cat_id, name_cat))
            #
            #    res['value']['asset_move_category_id'] = category_list
            #    return res
            else:
                if asset_move_ids:
                    if rec[0]['asset_module_id']:
                        for move in self.browse(cr, uid, asset_move_ids, context=context):
                            if move.asset_move_category_id.groups == 'alta':
                                category_ids = asset_move_category.search(cr, uid, [('groups', '=', 'baja'),
                                                                                    ('code', 'not in', ('24','26','27','29'))])
                                for cat_id in category_ids:
                                    name_cat = asset_move_category.read(cr, uid, cat_id, ['name'], context)['name']
                                    category_list.append((cat_id, name_cat))
                                    category_list_aux.append(cat_id)

                                res['value']['asset_move_category_id'] = category_list
                                res['value']['move_category_domain'] = category_list_aux
                                #res['domain']['asset_move_category_id'] = [('id', 'in', category_ids)]
                                return res
                    else:
                        for move in self.browse(cr, uid, asset_move_ids, context=context):
                            if move.asset_move_category_id.groups == 'alta':
                                #category_id = asset_move_category.search(cr, uid, [('code', '=', '11')])
                                category_ids = asset_move_category.search(cr, uid, [('groups', '!=', 'alta'),
                                                                                    ('code', 'not in', ('24','26','27','29'))])
                                #category_ids.append(category_id[0])

                                for cat_id in category_ids:
                                    name_cat = asset_move_category.read(cr, uid, cat_id, ['name'], context)['name']
                                    category_list.append((cat_id, name_cat))
                                    category_list_aux.append(cat_id)

                                res['value']['asset_move_category_id'] = category_list
                                res['value']['move_category_domain'] = category_list_aux
                                #res['domain']['asset_move_category_id'] = [('id', 'in', category_ids)]
                                return res
                elif rec[0]['initial_load_id']:
                    if rec[0]['asset_module_id']:
                        category_ids = asset_move_category.search(cr, uid, [('groups', '=', 'baja'),
                                                                    ('code', 'not in', ('24','26','27','29'))])
                    else:
                        #category_id = asset_move_category.search(cr, uid, [('code', '=', '11')])
                        category_ids = asset_move_category.search(cr, uid, [('groups', '!=', 'alta'),
                                                                        ('code', 'not in', ('24','26','27','29'))])
                    #category_ids.append(category_id[0])

                    for cat_id in category_ids:
                        name_cat = asset_move_category.read(cr, uid, cat_id, ['name'], context)['name']
                        category_list.append((cat_id, name_cat))
                        category_list_aux.append(cat_id)

                    res['value']['asset_move_category_id'] = category_list
                    res['value']['move_category_domain'] = category_list_aux
                    #res['domain']['asset_move_category_id'] = [('id', 'in', category_id)]
                    return res
                else:
                    category_ids = asset_move_category.search(cr, uid, [('groups', '=', 'alta'),
                                                                    ('code', 'not in', ('24','26','27','01','28'))])
                    for cat_id in category_ids:
                        name_cat = asset_move_category.read(cr, uid, cat_id, ['name'], context)['name']
                        category_list.append((cat_id, name_cat))
                        category_list_aux.append(cat_id)

                    res['value']['asset_move_category_id'] = category_list
                    res['value']['move_category_domain'] = category_list_aux
                    #res['domain']['asset_move_category_id'] = [('id', 'in', category_ids)]
        return res

    def on_change_asset_module(self, cr, uid, ids, asset_module, context=None):
        res = {'value': {}, 'domain': {}}
        asset_move_category = self.pool.get('df.asset.move.category')
        move_obj = self.pool.get('df.asset.move')
        asset_obj = self.pool.get('account.asset.asset')
        asset_module_obj = self.pool.get('df.asset.module')
        val = {'company': '',
               'company_id': '',
               'company_code': '',
               'address': '',
               #'inventory_number': '',
               'description': '',
               'area': '', }
        res['value']['asset_move_category_code'] = '-1'
        if asset_module:
            rec = asset_module_obj.read(cr, uid, [asset_module])
        if rec:
            res['value']['description'] = rec[0]['note']
            res['value']['company_id'] = rec[0]['company_id']
            #val['description'] = rec[0]['note']
            asset_company_id = self.pool.get('res.company')
            calle = ''
            numero = ''
            entre_calle1 = ''
            entre_calle2 = ''
            provincia = ''
            municipio = ''
            pais = ''

            company_code = asset_company_id.browse(cr, uid, rec[0]['company_id'][0], context=context)
            res['value']['company'] = company_code.name
            res['value']['company_code'] = company_code.code

            if company_code.street != False:
                calle = str(company_code.street)
            if company_code.number != False:
                numero = str(', #') + str(company_code.number)
            if company_code.street2 != False:
                entre_calle1 = str(', entre ') + str(company_code.street2)
            if company_code.street3 != False:
                entre_calle2 = str(' y ') + str(company_code.street3)
            if company_code.municipality_id.id != False and company_code.street != False:
                municipio = str(', ') + str(company_code.municipality_id.name) + str(', ')
            elif company_code.municipality_id.id != False and company_code.street == False:
                municipio = str(company_code.municipality_id.name) + str(', ')
            if company_code.state_id.id != False:
                provincia = str(company_code.state_id.name) + str(', ')
            if company_code.country_id.id != False:
                pais = str(company_code.country_id.name)

            val['address'] = calle + numero + entre_calle1 + entre_calle2 + municipio + provincia + pais
            res['value']['address'] = calle + numero + entre_calle1 + entre_calle2 + municipio + provincia + pais
            asset_area = self.pool.get('df.resp.area')
            res['value']['asset_move_category_id'] = False
            res['value']['move_group_type'] = False
            res['value']['sale_amount'] = False
            res['value']['valuation_amount'] = False
            res['value']['accumulated_depreciation_amount'] = False
            res['value']['asset_move_category_code'] = '-1'
            if rec[0]['area']:
                areaname = asset_area.read(cr, uid, [rec[0]['area'][0]])
                res['value']['area'] = areaname[0]['name']
            asset_module_move_ids = self.search(cr, uid,
                                                [('asset_module_id', '=', asset_module), ('state', '=', 'confirmed')])
            category_list = [('-1', '')]
            if rec[0]['state'] == 'idler':
                category_id = asset_move_category.search(cr, uid, [('code', '=', '27')])
                for cat_id in category_id:
                    name_cat = asset_move_category.read(cr, uid, cat_id, ['name'], context)['name']
                    category_list.append((cat_id, name_cat))

                res['value']['asset_move_category_id'] = category_list
            else:
                if asset_module_move_ids:
                    for move in self.browse(cr, uid, asset_module_move_ids, context=context):
                        if move.asset_move_category_id.groups == 'alta':
                            category_id = asset_move_category.search(cr, uid, [('code', '=', '11')])
                            category_ids = asset_move_category.search(cr, uid, [('groups', '!=', 'alta'),
                                                                                ('code', 'not in', ('24','26','27'))])
                            category_ids.append(category_id[0])

                            for cat_id in category_ids:
                                name_cat = asset_move_category.read(cr, uid, cat_id, ['name'], context)['name']
                                category_list.append((cat_id, name_cat))

                            res['value']['asset_move_category_id'] = category_list
                            return res
                elif rec[0]['initial_load_id']:
                    category_id = asset_move_category.search(cr, uid, [('code', '=', '11')])
                    category_ids = asset_move_category.search(cr, uid, [('groups', '!=', 'alta'),
                                                                        ('code', 'not in', ('24','26','27'))])
                    category_ids.append(category_id[0])

                    for cat_id in category_ids:
                        name_cat = asset_move_category.read(cr, uid, cat_id, ['name'], context)['name']
                        category_list.append((cat_id, name_cat))

                    res['value']['asset_move_category_id'] = category_list
                    return res
                else:
                    category_ids = asset_move_category.search(cr, uid, [('groups', '=', 'alta'),
                                                                        ('code', 'not in', ('11', '24','26','27'))])
                    for cat_id in category_ids:
                        name_cat = asset_move_category.read(cr, uid, cat_id, ['name'], context)['name']
                        category_list.append((cat_id, name_cat))

                    res['value']['asset_move_category_id'] = category_list
        return res

    def on_change_technical(self, cr, uid, ids, technical_id, context=None):
        '''
        Function that changes the position of the selected technical .
        @param cr: database cursor
        @param uid: current user id
        @type uid: integer
        @param technical_id: asset technical id
        @type technical_id: integer
        @param context: (optional) context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        @type context: dictionary
        @return: Returns a dictionary with the definition for the position of technical.
        '''
        val = {'technical_charge': ''}
        res = []
        if technical_id:
            employee_obj = self.pool.get('hr.employee')
            rec = employee_obj.browse(cr, uid, [technical_id])
            if rec:
                val['technical_charge'] = rec[0].job_id.position_id.name

        return {'value': val}

    def on_change_who_approve(self, cr, uid, ids, aprove_id, context=None):
        '''
        Function that changes the position of the employee in charge of approving the movement.
        @param cr: database cursor
        @param uid: current user id
        @type uid: integer
        @param aprove_id: the id of the approver move
        @type aprove_id: integer
        @param context: (optional) context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        @type context: dictionary
        @return: Returns a dictionary with the definition for the position of the employee.
        '''
        res = {'value': {}}
        if aprove_id:
            employee_obj = self.pool.get('hr.employee')

            rec = employee_obj.browse(cr, uid, [aprove_id])
            if rec:
                res['value']['who_approve_model_charge'] = rec[0].job_id.position_id.name

        return res

    def onchange_area_resp(self, cr, uid, ids, reception_area, context=None):
        '''
        Function that changes the receiver from the receiving area selected.
        @param cr: database cursor
        @param uid: current user id
        @type uid: integer
        @param reception_area: the id of the receiving area
        @type reception_area: integer
        @param context: (optional) context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        @type context: dictionary
        @return: Returns a dictionary with the definition for the receiver.
        '''
        res = {'value': {}, 'domain': {}}
        if reception_area:
            reception_area_obj = self.pool.get('df.resp.area')
            #rec = reception_area_obj.read(cr, uid, [reception_area])
            #a = []
            employee_ids = []
            area_obj = reception_area_obj.browse(cr, uid, reception_area, context=context)
            #print tuple(rec[0]['employee_ids'])
            #a.append(rec[0]['responsible'][0])
            #for responsible_id in rec[0]['employee_ids']:
            #    a.append(responsible_id)
            employee_ids.append(area_obj.responsible.id)
            #res['value']['receiver_name'] = rec[0]['responsible'][0]
            res['value']['receiver_name'] = False
            if employee_ids:
                res['domain']['receiver_name'] = ('id', 'in', (employee_ids)),
                res['value']['receiver_name'] = area_obj.responsible.id
            else:
                res['value']['receiver_name'] = False
                res['domain']['receiver_name'] = ('id', 'in', (False)),

        return res

    def onchange_company_area(self, cr, uid, ids, company, asset_id, asset_module_id, context=None):
        res = {'value': {}, 'domain': {}}
        reception_area_obj = self.pool.get('df.resp.area')
        asset_obj = self.pool.get('account.asset.asset')
        asset_module_obj = self.pool.get('df.asset.module')
        if asset_id:
            area = asset_obj.browse(cr, uid, asset_id)
        else:
            area = asset_module_obj.browse(cr, uid, asset_module_id)
        a = []
        if company:
            reception_area_ids = reception_area_obj.search(cr, uid, [('company_id', '=', company)])
            if reception_area_ids:
                for reception_area_id in reception_area_ids:
                    if not area.asset_module_id:
                        if reception_area_id != area.area.id:
                            a.append(reception_area_id)
                    else:
                        if reception_area_id == area.area.id:
                            a.append(reception_area_id)
                res['domain']['reception_area'] = ('id', 'in', a),
            else:
                res['domain']['reception_area'] = ('id', 'in', (False)),
        return res

    def onchange_depreciation_date(self, cr, uid, ids, depreciation_date, context=None):
        res = {'value': {}}
        date = time.strftime('%Y-%m-%d')
        if ids:
            move = self.browse(cr, uid, ids[0], context=context)
            if depreciation_date < move.depreciation_date:
                warning = {'title': _('Warning!'),
                           'message': _('The depreciation start date can not be less than the earlier date.')
                }
                return {'value': {'depreciation_date': False}, 'warning': warning}
        else:
            # if isinstance(depreciation_date,list):
            #     depreciation_date = datetime.strptime(depreciation_date[0],'%d/%m/%Y').strftime('%Y-%m-%d')
            # else:
            #     depreciation_date = datetime.strptime(depreciation_date,'%d/%m/%Y').strftime('%Y-%m-%d')
            if depreciation_date < date:
                warning = {'title': _('Warning!'),
                           'message': _('The depreciation start date can not be less than the current date.')
                }
                return {'value': {'depreciation_date': False}, 'warning': warning}
        return {'value': {'depreciation_date': depreciation_date}}

    def onchange_emission_date(self, cr, uid, ids, emission_date, context=None):
        res = {'value':{}}
        date = time.strftime('%Y-%m-%d')
        if ids:
            move = self.browse(cr, uid, ids[0], context=context)
            if emission_date < move.emission_date:
                warning = {'title': _('Warning!'),
                           'message': _('The emission date can not be less than the earlier date.')
                }
                return {'value': {'emission_date': False}, 'warning': warning}
        else:
            if emission_date < date:
                warning = {'title': _('Warning!'),
                           'message': _('The emission date can not be less than the current date.')
                }
                return {'value': {'emission_date': False}, 'warning': warning}
        return {'value': {'emission_date': emission_date}}

    def onchange_date(self, cr, uid, ids, date, context=None):
        res = {'value':{}}
        operation_date = time.strftime('%Y-%m-%d')
        if ids:
            move = self.browse(cr, uid, ids[0], context=context)
            if date < move.date:
                warning = {'title': _('Warning!'),
                           'message': _('The operation date can not be less than the earlier date.')
                }
                return {'value': {'date': False}, 'warning': warning}
        else:
            if date < operation_date:
                warning = {'title': _('Warning!'),
                           'message': _('The operation date can not be less than the current date.')
                }
                return {'value': {'date': False}, 'warning': warning}
        return {'value': {'date': date}}

    def onchange_reception_date(self, cr, uid, ids, reception_date, context=None):
        '''
        Function that validates and controls changes in the reception date.
        @param cr: database cursor
        @param uid: current user id
        @type uid: integer
        @param reception_date: reception date
        @type reception_date: string
        @param context: (optional) context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        @type context: dictionary
        @return: Returns a dictionary with the definition for the reception date.
        @raise Warning: * If the reception date is less than the previous reception date.
        @raise Warning: * If the reception date is less than the current date.
        '''
        res = {'value':{}}
        date = time.strftime('%Y-%m-%d')
        if ids:
            move = self.browse(cr, uid, ids[0], context=context)
            if reception_date < move.reception_date:
                warning = {'title': _('Warning!'),
                           'message': _('The reception date can not be less than the earlier date.')
                }
                return {'value': {'reception_date': False}, 'warning': warning}
        else:
            if reception_date < date:
                warning = {'title': _('Warning!'),
                           'message': _('The reception date can not be less than the current date.')
                }
                return {'value': {'reception_date': False}, 'warning': warning}
        return {'value': {'reception_date': reception_date}}

    def onchange_authorization_date(self, cr, uid, ids, authorization_date, context=None):
        res = {'value': {}}
        date = time.strftime('%Y-%m-%d')
        if ids:
            move = self.browse(cr, uid, ids[0], context=context)
            if authorization_date < move.authorization_date:
                warning = {'title': _('Warning!'),
                           'message': _('The authorization date can not be less than the earlier date.')
                }
                return {'value': {'authorization_date': False}, 'warning': warning}
        else:
            if authorization_date < date:
                warning = {'title': _('Warning!'),
                           'message': _('The authorization date can not be less than the current date.')
                }
                return {'value': {'authorization_date': False}, 'warning': warning}
        return {'value': {'authorization_date': authorization_date}}

    def fields_get(self, cr, uid, allfields=None, context=None, write_access=True):
        '''
        Reefiniendo the function 'fields_get' to validate the employee responsible \
        for approving movimentos have the required permissions.
        @param cr: database cursor
        @param uid: current user id
        @type uid: integer
        @param allfields: list of fields
        @type allfields: list
        @param context: (optional) context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        @type context: dictionary
        @return: Returns a dictionary whit the definition of each field
        '''
        res = super(df_asset_move, self).fields_get(cr, uid, allfields, context, write_access)
        group_name = self.pool .get('res.groups').search(cr, uid, [('name','=','Approve Moves')], context=context)
        users = self.pool.get('res.users').search(cr, uid, [('groups_id','in',group_name)], context=context)

        employee_ids = []
        if users:
            for user in users:
                employee_id = self.pool.get('hr.employee').search(cr, uid, [('user_id', '=', user)], context=context)
                if employee_id:
                    for e in employee_id:
                        employee_ids.append(e)

        for field in res:
            if field == 'who_approve_model':
                #res[field].setdefault('domain', {})
                res[field]['domain'] =str([('id', 'in', employee_ids)])
            # if field == 'asset_move_category_id':
            #     res[field]['domain'] =str([('id', 'in', employee_ids)])
        #res['who_approve_model']['domain'] =[('id', 'in', employee_ids)]
        return res

    def fields_view_get(self, cr, uid, view_id=None, view_type=False,
                        context=None, toolbar=False, submenu=False):
        '''
        Redefining the function 'fields_view_get' to change the visibility of some \
        buttons in form view and the tree view if the connected user has the necessary \
        permissions.
        @param cr: database cursor
        @param uid: current user id
        @type uid: integer
        @param view_id: ids list views
        @type view_id: integer
        @param view_type: type of list view
        @type view_type: string
        @@param context: (optional) context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        @type context: dictionary
        @param toolbar: contains a list of reports, wizards, and links related
         to current model
        @return: Returns a dict that contains definition for fields, views,
        and toolbars.
        '''
        if context is None:
            context = {}
        context['view_mode'] = True
        res = super(df_asset_move, self).fields_view_get(cr, uid,
                                                              view_id, view_type, context=context, toolbar=toolbar, submenu=submenu)
        user_obj = self.pool.get('res.users')
        user = user_obj.browse(cr, uid, uid)
        group_name = self.pool .get('res.groups').search(cr, uid, [('name', '=', 'Approve Moves')], context=context)
        group_name_accountant = self.pool .get('res.groups').search(cr, uid, [('name', '=', 'Accountant')], context=context)
        group_name_manager = self.pool .get('res.groups').search(cr, uid, [('name', '=', 'Manager')], context=context)
        user_id = user_obj.search(cr, uid, [('id','=', uid), ('groups_id','in', group_name)], context=context)
        if not user_id:
            document = etree.XML(res['arch'])
            nodes_button_asset = document.xpath("//button[@name='approve']")
            if view_type == 'tree':
                for node_button_asset in nodes_button_asset:
                    node_button_asset.set('invisible', "True")
                    orm.setup_modifiers(node_button_asset, None,
                                             context=context, in_tree_view=True)
            elif view_type == 'form':
                for node_button_asset in nodes_button_asset:
                    node_button_asset.set('invisible', "True")
                    orm.setup_modifiers(node_button_asset, None,
                                        context=context, in_tree_view=False)
            res['arch'] = etree.tostring(document)
        user_manager_id = user_obj.search(cr, uid, [('id','=', uid), ('groups_id','not in', group_name_manager)], context=context)
        user_accountant_id = user_obj.search(cr, uid, [('id','=', uid), ('groups_id','not in', group_name_accountant)], context=context)
        if user_manager_id and user_accountant_id:
            document = etree.XML(res['arch'])
            nodes_button_confirm_asset = document.xpath("//button[@name='confirm']")
            nodes_button_revert_asset = document.xpath("//button[@name='revert']")
            nodes_button_cancel_asset = document.xpath("//button[@name='cancel']")
            if view_type == 'tree':
                for node_button_confirm_asset in nodes_button_confirm_asset:
                    node_button_confirm_asset.set('invisible', "True")
                    orm.setup_modifiers(node_button_confirm_asset, None,
                                             context=context, in_tree_view=True)
                for node_button_revert_asset in nodes_button_revert_asset:
                    node_button_revert_asset.set('invisible', "True")
                    orm.setup_modifiers(node_button_revert_asset, None,
                                             context=context, in_tree_view=True)
                for node_button_cancel_asset in nodes_button_cancel_asset:
                    node_button_cancel_asset.set('invisible', "True")
                    orm.setup_modifiers(node_button_cancel_asset, None,
                                             context=context, in_tree_view=True)
            elif view_type == 'form':
                for node_button_confirm_asset in nodes_button_confirm_asset:
                    node_button_confirm_asset.set('invisible', "True")
                    orm.setup_modifiers(node_button_confirm_asset, None,
                                             context=context, in_tree_view=False)
                for node_button_revert_asset in nodes_button_revert_asset:
                    node_button_revert_asset.set('invisible', "True")
                    orm.setup_modifiers(node_button_revert_asset, None,
                                             context=context, in_tree_view=False)
                for node_button_cancel_asset in nodes_button_cancel_asset:
                    node_button_cancel_asset.set('invisible', "True")
                    orm.setup_modifiers(node_button_cancel_asset, None,
                                             context=context, in_tree_view=False)
            res['arch'] = etree.tostring(document)
        return res


    _defaults = {
        'state': 'draft',
        'asset_move_category_code': '-1',
#        'emission_number': _emission_number,
        'emission_number': lambda self, cr, uid, context={}: self.pool.get('ir.sequence').get(cr, uid,
                                                                                             'move_asset_sequence'),
        'emission_date': datetime.now().strftime('%Y-%m-%d'),
        'date': datetime.now().strftime('%Y-%m-%d'),
        'depreciation_date': (datetime.now() + relativedelta(months=1)).strftime('%Y-%m-%d'),
        'authorization_date': datetime.now().strftime('%Y-%m-%d'),
        'who_elaborate_model': lambda self, cr, uid, c: self.pool.get('res.users').browse(cr, uid, uid, c).name,
        'revert_move': True,
        'module_move': False,
        'move_category_domain': [],
        'is_linking_module': False
    }

df_asset_move()


class account_asset_depreciation_line(osv.osv):
    """
    Class purpose:
        - To save all data related to the depreciation of assets

    Type of inheritances used:
        - Class Inheritance.

    Inheritance Purpose:
        - Used to extend the functionalities of the asset depreciation.

    Inherited model:
        - account.asset.depreciation.line

    Model Fields:

        - company_id: { type: (many2one), help: (Company) }
        - company_code: { type: (char), help: (Company code) }
        - inventory_number: { type: (char), help: (Number inventory) }
        - purchase_value: { type: (float), help: (Acquisition value) }
        - discharge_date: { type: (date), help: (Discharge date) }
        - close_date: { type: (date), help: (Close date) }
        - depreciation_tax: { type: (float), help: (Depreciation tax) }
        - remaining_value: { type: (float), help: (Amount to Depreciate) }
        - state: { type: (selection), help: (State), values: (Draft, Ready, Posted) }
        - move_check: { type: (function), help: (Moves posted) }
        - amount: { type: (float), help: (Depreciation Amount) }
        - wizard_id: { type: (many2one), help: (Depreciation with error) }
        - category_id: { type: (many2one), help: (Asset category) }
        - depreciated_value: { type: (float), help: (Amount Already Depreciated) }
        - emission_number: { type: (char), help: (Number of model) }
		- asset_module_id: { type: (many2one), help: (Asset module) }
        - asset_id: { type: (many2one), help: (Asset) }
        - is_check: { type: (boolean), help: (Is check the depreciation asset) }

    Related Views:
        - view_depreciation_line_search_tree: {type : (tree) }

        - view_depreciation_line_search: {type : (search) }


    """
    _name = 'account.asset.depreciation.line'
    _description = 'Asset depreciation line'
    _inherit = 'account.asset.depreciation.line'

    def _get_move_check_ext(self, cr, uid, ids, name, args, context=None):
        res = {}
        account_move_obj = self.pool.get('account.move')
        for line in self.browse(cr, uid, ids, context=context):
            res[line.id] = False
            if line.state == 'posted':
                res[line.id] = True
        return res

    _columns = {
        'company_id': fields.many2one('res.company', 'Company', readonly=True),
        'company_code': fields.char('Company code', size=16, readonly=True),
        'inventory_number': fields.char('Number inventory', size=16, readonly=True),
        'purchase_value': fields.float('Acquisition value', readonly=True),
        'discharge_date': fields.date('Discharge date', help="Discharge date", readonly=True),
        'close_date': fields.date('Close date', help="Close date", readonly=True),
        'depreciation_tax': fields.float('Depreciation tax'),
        'remaining_value': fields.float('Amount to Depreciate', required=True,digits_compute=dp.get_precision('Account')),
        'amount': fields.float('Depreciation Amount', required=True,digits_compute=dp.get_precision('Account')),
        'state': fields.selection([('draft', 'Draft'), ('ready', 'Ready'), ('posted', 'Posted')], 'State', required=True),
        'move_check': fields.function(_get_move_check_ext, method=True, type='boolean', string='Posted', store=True),
        'wizard_id':fields.many2one('df.asset.depreciation.error', 'Wizard', required=False),
        'category_id': fields.many2one('account.asset.category', 'Asset category'),
        'depreciated_value': fields.float('Amount Already Depreciated ', required=True),
        'emission_number': fields.char("Number of model", size=255, states={'confirmed': [('ready', True)], 'canceled': [('ready', True)]}),
		'asset_module_id': fields.many2one('df.asset.module', 'Asset', required=False),
        'asset_id': fields.many2one('account.asset.asset', 'Asset', required=False),
        'is_check': fields.boolean('Is check the depreciation asset'),
        'asset_or_module': fields.char("Module Asset and Asset", size=255),
    }

    _order = 'depreciation_date'

    def check_backs_depreciation(self, cr, uid, ids, context=None):
        depreciation_line = self.browse(cr, uid, ids, context=context)
        depreciation_line = depreciation_line[0]
        depreciation_line_ids = self.search(cr, uid, [('sequence', '<', depreciation_line.sequence),
                                                      ('asset_id', '=', depreciation_line.asset_id.id)], limit=1,
                                            order="sequence desc")
        depreciation_line = self.browse(cr, uid, depreciation_line_ids, context=context)
        if depreciation_line:
            depreciation_line = depreciation_line[0]
            if not depreciation_line.move_id:
                return False
            else:
                return True
        return False

    def check_depreciation_now(self, cr, uid, ids, context=None):
        depreciation_line = self.browse(cr, uid, ids, context=context)
        depreciation_line = depreciation_line[0]
        period_obj = self.pool.get('account.period')
        asset_period_close_obj = self.pool.get('df.asset.period.close')
        now_date = time.strftime('%Y-%m-%d')
        period_ids = period_obj.find(cr, uid, now_date, context=context)
        period_objs = period_obj.browse(cr, uid, period_ids, context)
        period_objs = period_objs[0]
        if period_objs.date_start != depreciation_line.depreciation_date:
            #pero si el período de esta depreciación que no es la
            #actual, no ha cerrado entonces
            #retorno true
            depreciation_period_ids = period_obj.find(cr, uid, depreciation_line.depreciation_date, context=context)
            asset_period_close_id = asset_period_close_obj._get_last_period(cr, uid, [], context=context)
            if depreciation_period_ids:
                if depreciation_period_ids[0] == asset_period_close_id:
                    return True
                else:
                    return False
            return False
        else:
            return False
        return True

    def period_close(self, cr, uid, ids, context=None):
        period_obj = self.pool.get('account.period')
        depreciation_line = self.browse(cr, uid, ids, context=context)
        depreciation_line = depreciation_line[0]
        period_ids = period_obj.find(cr, uid, depreciation_line.depreciation_date, context=context)
        period_objs = period_obj.browse(cr, uid, period_ids, context)

        if period_objs:
            for period_obj in period_objs:
                if not period_obj.special:
                    if period_obj.state == 'draft':
                        return True
                    else:
                        return False

        return False

    def period_actual(self, cr, uid, ids, context=None):
        period_obj = self.pool.get('account.period')
        now_date = datetime.now()
        for depreciation_line in self.browse(cr, uid, ids, context=context):
            if now_date.month < datetime.strptime(depreciation_line.depreciation_date,'%Y-%m-%d').month:
                return False
        #period_ids = period_obj.find(cr, uid, depreciation_line.depreciation_date, context=context)
        #period_objs = period_obj.browse(cr, uid, period_ids, context)

        #if period_objs:
        #    for period_obj in period_objs:
        #        if not period_obj.special:
        #            if period_obj.date_start <= now_date and period_obj.state == 'draft':
        #                return True
        #            else:
        #                return False

        return True

    def account_journal_validate(self, cr, uid, ids, context=None):

        for line in self.browse(cr, uid, ids, context=context):
            if line.asset_id:
                if not line.asset_id.category_id.journal_id:
                    raise osv.except_osv(_('Warning !'), _('Do not have journal type configure.'))
                if not line.asset_id.category_id.account_depreciation_id.id:
                    raise osv.except_osv(_('Warning !'), _('Do not have depreciation account configure.'))

                if not line.asset_id.category_id.account_expense_depreciation_id.id:
                    raise osv.except_osv(_('Warning !'), _('Do not have the depreciation expense account configure.'))
            else:
                if not line.asset_module_id.category_id.journal_id:
                    raise osv.except_osv(_('Warning !'), _('Do not have journal type configure.'))
                if not line.asset_module_id.category_id.account_depreciation_id.id:
                    raise osv.except_osv(_('Warning !'), _('Do not have depreciation account configure.'))

                if not line.asset_module_id.category_id.account_expense_depreciation_id.id:
                    raise osv.except_osv(_('Warning !'), _('Do not have the depreciation expense account configure.'))



                # if not line.asset_id.category_id.account_analytic_id:
                #     raise osv.except_osv(_('Warning !'), _('You do not have the investment account configured.'))

    def before_period_posted(self, cr, uid, ids, context=None):
        for depreciation_line in self.browse(cr, uid, ids, context):
            lines_ids = []
            if depreciation_line.asset_id:
                asset = depreciation_line.asset_id
                lines_ids = self.search(cr, uid, [('asset_id', '=', asset.id)])
            if depreciation_line.asset_module_id:
                asset_module = depreciation_line.asset_module_id
                lines_ids = self.search(cr, uid, [('asset_module_id', '=', asset_module.id)])
            var = False
            for line in self.browse(cr, uid, lines_ids, context):
                if line.id == depreciation_line.id:
                    var=True
                elif not var and line.state != 'posted':
                    return True
        return False


    def validate_create_move_rules(self, cr, uid, ids, context=None):
        if not self.period_close(cr, uid, ids, context=context):
            raise osv.except_osv(_('Warning !'),
                                 _('You can not create move of depreciation in period close.'))
        if not self.period_actual(cr, uid, ids, context=context):
            raise osv.except_osv(_('Warning !'),
                                 _('You can not create move of depreciation for a month greater than current month.'))
        if self.before_period_posted(cr, uid, ids, context=context):
            raise osv.except_osv(_('Warning !'),
                                 _('You can not create move of depreciation because there previous months without depreciate.'))


        self.account_journal_validate(cr, uid, ids, context=context)
        #if not self.check_backs_depreciation(cr, uid, ids, context=context):
        #    raise osv.except_osv(_('Warning !'),
        #_('You can not create move of depreciation that have previous depreciation line open.'))
        #if self.check_depreciation_now(cr, uid, ids, context=context):
        #    raise osv.except_osv(_('Warning !'),
        #                         _('You can not create move of depreciation that have previous depreciation line open.'))

        return True

    def compute_year_depreciation_tax(self, cr, uid, asset_id, asset_module_id, depreciation_date, context=None):

        ym = 0

        current_year = depreciation_date.strftime('%Y')
        if asset_id:
            depreciation_line_ids = self.search(cr, uid, [('asset_id', '=', asset_id)])
        else:
            depreciation_line_ids = self.search(cr, uid, [('asset_module_id', '=', asset_module_id)])
        if depreciation_line_ids:
            depreciation_objs = self.browse(cr, uid, depreciation_line_ids, context)
            ym = [s.amount for s in depreciation_objs if
                  datetime.strptime(s.depreciation_date, '%Y-%m-%d').year == int(current_year)]
        a = sum(ym)
        return a

    def create_move(self, cr, uid, ids, context=None):
        depreciation_line = self.browse(cr, uid, ids, context=context)
        depreciation_line = depreciation_line[0]
        self.validate_create_move_rules(cr, uid, ids, context=context)
        can_close = False
        if context is None:
            context = {}
        asset_obj = self.pool.get('account.asset.asset')
        asset_module_obj = self.pool.get('df.asset.module')
        period_obj = self.pool.get('account.period')
        move_obj = self.pool.get('account.move')
        move_line_obj = self.pool.get('account.move.line')
        currency_obj = self.pool.get('res.currency')
        created_move_ids = []
        for line in self.browse(cr, uid, ids, context=context):
            if line.asset_id:
                asset_or_module_id = line.asset_id
                asset_line_ids = line.asset_id.id
                asset_or_module_line = 'asset_id'
            else:
                asset_or_module_id = line.asset_module_id
                asset_line_ids = line.asset_module_id.id
                asset_or_module_line = 'asset_module_id'
            if currency_obj.is_zero(cr, uid, asset_or_module_id.currency_id, line.remaining_value):
                can_close = True
            #depreciation_date = asset_or_module_id.prorata and asset_or_module_id.purchase_date or time.strftime('%Y-%m-%d')
            period_ids = period_obj.find(cr, uid, depreciation_line.depreciation_date, context=context)
            period_objs = period_obj.browse(cr, uid, period_ids, context)
            company_currency = asset_or_module_id.company_id.currency_id.id
            current_currency = asset_or_module_id.currency_id.id
            context.update({'date':depreciation_line.depreciation_date})
            amount = currency_obj.compute(cr, uid, current_currency, company_currency, line.amount, context=context)
            sign = asset_or_module_id.category_id.journal_id.type = 'purchase' and 1 or -1
            asset_name = asset_or_module_id.name
            reference = line.name
            # reference = line.emission_number
            if context.get('is_revert', False):
                msg_depreciation = "Revert depreciation of asset "
            else:
                msg_depreciation = "Depreciation of asset "
            msg_period = "Period "
            move_vals = {
                'name': asset_name,
                'date': depreciation_line.depreciation_date,
                'ref': reference,
                'narration': _(msg_depreciation) + asset_name + " " + asset_or_module_id.code + msg_period + period_objs[0].name,
                #'period_id': period_ids and period_ids[0] or False,
                'period_id': [period_id for period_id in period_objs if not period_id.special][0].id,
                'journal_id': asset_or_module_id.category_id.journal_id.id,
                'module': 'df_asset',
            }
            move_id = move_obj.create(cr, uid, move_vals, context=context)
            journal_id = asset_or_module_id.category_id.journal_id.id
            partner_id = asset_or_module_id.partner_id.id
            if context.get('is_revert',False):
                move_line_obj.create(cr, uid, {
                    'name': asset_name,
                    'ref': reference,
                    'move_id': move_id,
                    'account_id': asset_or_module_id.category_id.account_depreciation_id.id,
                    'debit': amount,
                    'credit': 0.0,
                    'period_id': [period_id for period_id in period_objs if not period_id.special][0].id,
                    'journal_id': journal_id,
                    'partner_id': partner_id,
                    'currency_id': company_currency <> current_currency and current_currency or False,
                    'amount_currency': company_currency <> current_currency and - sign * line.amount or 0.0,
                    'date': depreciation_line.depreciation_date,
                }, context=context)
                move_line_obj.create(cr, uid, {
                    'name': asset_name,
                    'ref': reference,
                    'move_id': move_id,
                    'account_id': asset_or_module_id.category_id.account_expense_depreciation_id.id,
                    'credit': amount,
                    'debit': 0.0,
                    'period_id': [period_id for period_id in period_objs if not period_id.special][0].id,
                    'journal_id': journal_id,
                    'partner_id': partner_id,
                    'currency_id': company_currency <> current_currency and current_currency or False,
                    'amount_currency': company_currency <> current_currency and sign * line.amount or 0.0,
                    'analytic_account_id': asset_or_module_id.area.account_analytic_id.id,
                    'indicator_id': asset_or_module_id.category_id.indicator_id.id,
                    'date': depreciation_line.depreciation_date,
                    asset_or_module_line: asset_or_module_id.id
                }, context=context)
                self.write(cr, uid, line.id, {'move_id': False,'state':'draft'}, context=context)
                if line.asset_module_id:
                    value_amount_depreciation = line.asset_module_id.value_amount_depreciation - amount
                    asset_module_obj.write(cr, uid, [line.asset_module_id.id], {'value_amount_depreciation': value_amount_depreciation}, context)
                    for account_asset in line.asset_module_id.account_asset_asset_ids:
                        account_asset_line_id = self.search(cr, uid, [('asset_id', '=', account_asset.id), ('depreciation_date','=',line.depreciation_date)])
                        if account_asset_line_id and account_asset.state == 'open' :
                            account_asset_line = self.browse(cr, uid, account_asset_line_id, context)
                            value_amount_depreciation_asset = account_asset.value_amount_depreciation - account_asset_line[0].amount
                            self.write(cr, uid,account_asset_line_id[0], {'move_id': False, 'state': 'draft'}, context=context)
                            asset_obj.write(cr, uid, [account_asset.id], {'value_amount_depreciation': value_amount_depreciation_asset}, context)
            else:
                move_line_obj.create(cr, uid, {
                    'name': asset_name,
                    'ref': reference,
                    'move_id': move_id,
                    'account_id': asset_or_module_id.category_id.account_depreciation_id.id,
                    'debit': 0.0,
                    'credit': amount,
                    'period_id': [period_id for period_id in period_objs if not period_id.special][0].id,
                    'journal_id': journal_id,
                    'partner_id': partner_id,
                    'currency_id': company_currency <> current_currency and current_currency or False,
                    'amount_currency': company_currency <> current_currency and - sign * line.amount or 0.0,
                    'date': depreciation_line.depreciation_date,
                }, context=context)
                move_line_obj.create(cr, uid, {
                    'name': asset_name,
                    'ref': reference,
                    'move_id': move_id,
                    'account_id': asset_or_module_id.category_id.account_expense_depreciation_id.id,
                    'credit': 0.0,
                    'debit': amount,
                    'period_id': [period_id for period_id in period_objs if not period_id.special][0].id,
                    'journal_id': journal_id,
                    'partner_id': partner_id,
                    'currency_id': company_currency <> current_currency and current_currency or False,
                    'amount_currency': company_currency <> current_currency and sign * line.amount or 0.0,
                    'analytic_account_id': asset_or_module_id.area.account_analytic_id.id,
                    'indicator_id': asset_or_module_id.category_id.indicator_id.id,
                    'date': depreciation_line.depreciation_date,
                    asset_or_module_line: asset_or_module_id.id
                }, context=context)
                self.write(cr, uid, line.id, {'move_id': move_id, 'state': 'ready'}, context=context)
            created_move_ids.append(move_id)
            if can_close:
                asset_obj.move_close(cr, uid, [asset_or_module_id.id], context=context)
        #created_move_ids = super(account_asset_depreciation_line, self).create_move(cr, uid, ids, context)

        return created_move_ids

    def _check_moves(self, cr, uid, ids, method, context=None):
        account_move_obj = self.pool.get('account.move')

        for depreciation_line in self.browse(cr, uid, ids, context=context):
            #if account_move_obj.browse(cr, uid, [depreciation_line.move_id]):
            if depreciation_line.move_id:
                if method == 'write':
                    raise osv.except_osv(_('Error !'), _(
                        'You can not desactivate an depreciation line that contains some journal items.'))
                elif method == 'unlink':
                    raise osv.except_osv(_('Error !'),
                                         _('You can not remove an depreciation line containing journal items.'))
        return True

    def unlink(self, cr, uid, ids, context=None):
        self._check_moves(cr, uid, ids, "unlink", context=context)
        return super(account_asset_depreciation_line, self).unlink(cr, uid, ids, context=context)

    def set_to_posted(self, cr, uid, ids, context=None):
        return self.write(cr, uid, ids, {'state': 'posted'}, context=context)

    #def move_draft(self, cr, uid, ids, context=None):
    #    self.write(cr, uid, ids, { 'state' : 'draft' })
    #    return True

    def move_ready(self, cr, uid, ids, context=None):
        asset_obj = self.pool.get('account.asset.asset')
        depreciation_line = self.browse(cr, uid, ids, None)
        return self.create_move(cr, uid, ids, context)

    def move_posted(self, cr, uid, ids, context=None):
        self.write(cr, uid, ids, {'state': 'posted'})
        return True

    def move_draft(self, cr, uid, ids, context=None):
        period_obj = self.pool.get('account.period')
        move_obj = self.pool.get('account.move')
        move_line_obj = self.pool.get('account.move.line')
        if ids:
            for asset_depreciation_line in self.browse(cr, uid, ids, context=context):
                if not asset_depreciation_line.move_id:
                    return self.write(cr, uid, ids, {'state': 'draft' })
                asset_depreciation_line_after = self.search(cr, uid, [('depreciation_date','>',asset_depreciation_line.depreciation_date),('state','in',('ready','posted'))])
                if asset_depreciation_line_after:
                    raise osv.except_osv(_('Warning'),
                                     _('You can not reverse the depreciation because no proof made ​​subsequent depreciation.'))
                else:
                    period_ids = period_obj.find(cr, uid, asset_depreciation_line.depreciation_date, context=context)
                    for period in period_obj.browse(cr, uid, period_ids, context):
                        if period.state == 'done':
                            raise osv.except_osv(_('Warning'),
                                     _('You can not reverse the depreciation periods and closed.'))
                if asset_depreciation_line.move_id.state == 'draft':
                    context.update({'delete': 'asset'})
                    return move_obj.unlink(cr, uid, [asset_depreciation_line.move_id.id], context)
                    #move_line_obj = move_line_obj.search(cr, uid, [('move_id','=',asset_depreciation_line.move_id.id)],context)
                    #if move_line_ids:
                    #    move_line_obj.unlink(self, cr, uid, move_line_ids, context=None)
            context['is_revert']=True
        return self.create_move(cr, uid, ids, context)

    def fields_view_get(self, cr, uid, view_id=None, view_type=False,
                        context=None, toolbar=False, submenu=False):

        if context is None:
            context = {}
        context['view_mode'] = True
        res = super(account_asset_depreciation_line, self).fields_view_get(cr, uid,
                                                           view_id, view_type, context=context, toolbar=toolbar, submenu=submenu)

        if view_type in ['tree']:
            document = etree.XML(res['arch'])
            if context.has_key('category')\
            and not context.has_key('asset'):
                nodes_asset_id = document.xpath(
                    "//field[@name='asset_id']")
                for node_asset_id in nodes_asset_id:
                    node_asset_id.set('invisible', "False")
                    orm.setup_modifiers(node_asset_id, None,
                                        context=context, in_tree_view=False)
            if context.has_key('depreciation_date'):
                nodes_depreciation_date = document.xpath(
                    "//field[@name='depreciation_date']")
                for node_depreciation_date in nodes_depreciation_date:
                    node_depreciation_date.set('invisible', "True")
                    orm.setup_modifiers(node_depreciation_date, None,
                                        context=context, in_tree_view=True)
            res['arch'] = etree.tostring(document)
        return res


    _defaults = {
        'state': 'draft',
        'is_check': True,
        'emission_number': lambda self, cr, uid, context={}: self.pool.get('ir.sequence').get(cr, uid,
                                                                                             'move_depreciation_asset_sequence')
    }


account_asset_depreciation_line()


class df_month_planning(osv.osv):
    _name = "df.month.planning"
    _description = "Month"
    _columns = {
        'name': fields.char('Month', size=64, required=True, translate=True),
        'number': fields.char('Number Month', size=64, required=True),
        'init_year': fields.boolean('Init Year'),
        'finish_year': fields.boolean('Finish Year'),
        #'asset_planning_month_depreciation': fields.many2one('df.monthly.depreciation.entries.lines','Asset Planning Depreciation Month'),
    }

df_month_planning()

class df_monthly_depreciation_entries(osv.osv):
    _name = "df.monthly.depreciation.entries"
    _description = "Entries the depreciation monthly"

    def name_get(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        if not ids:
            return []
            #reads = self.read(cr, uid, ids, ['name', 'code', 'category_id'], context=context)
        reads = self.browse(cr, uid, ids, context=context)
        res = []
        for record in reads:
            if record.asset_id:
                name = record.asset_id.id
            else:
                name = record.asset_module_id.id
            res.append((record.id, name))
        return res

    _columns = {
        #'asset_id': fields.one2many('account.asset.asset','asset_monthy_depreciation','Asset Depreciation Monthly'),
        'asset_id':fields.many2one('account.asset.asset', 'Asset Depreciation Monthly'),
        #'asset_module_id': fields.one2many('df.asset.module','asset_module_monthy_depreciation' ,'Asset module'),
        'asset_module_id':fields.many2one('df.asset.module', 'Asset module'),
        'date_high': fields.datetime('High date', readonly=True),
        'date_low': fields.datetime('Low date', readonly=True),
        'company_id': fields.many2one('res.company', 'Company', readonly=True),
        #'asset_month_depreciation_lines': fields.many2one('df.monthly.depreciation.entries.lines', 'Lines Depreciation Month')
        }
    _defaults = {
        'company_id': lambda self, cr, uid, context: self.pool.get('res.company')._company_default_get(cr, uid,
                                                                                                       'account.asset.asset',
                                                                                                       context=context),
    }

df_monthly_depreciation_entries()

class df_monthly_depreciation_entries_lines(osv.osv):
    _name = "df.monthly.depreciation.entries.lines"
    _description = "Entries the depreciation monthly"
    _columns = {
        #'month_line': fields.one2many('df.month.planning','asset_planning_month_depreciation','Planning month depreciation'),
        'month_line':fields.many2one('df.month.planning', 'Planning month depreciation'),
        #'depreciation_entries_id': fields.one2many('df.monthly.depreciation.entries', 'asset_month_depreciation_lines', 'Entries the depreciation'),
        'depreciation_entries_id':fields.many2one('df.monthly.depreciation.entries', 'Entries the depreciation'),
        'depreciation_value': fields.float('Depreciation value', required=True),
        'year': fields.char('Year', size=64, required=True),
        }

df_monthly_depreciation_entries_lines()

