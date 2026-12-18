from osv import fields, osv
#from ufw.util import msg
from openerp.tools.translate import _


#
# class df_asset_close_period_month(osv.osv_memory):
#     _name = "df_asset.close.period.moth"
#     _description = "Close Asset Monthly Period"
#
#     _columns = {
#         'type': fields.selection([('year', 'Year'),
#                                   ('month', 'Month')], 'Period'),
#         'period_month':fields.many2one('account.period', "Month"),
#         'period_year':fields.many2one('account.fiscalyear', "Year"),
#         'close':fields.boolean('Close')
#         }
#
#
# df_asset_close_period_month()

class df_account_period_close(osv.osv_memory):
    '''
    Solution accounting class accounts of the Company 'Desoft', by extension \
    class that inherits from the class of original bills 'OpenERP'. Add the \
    attribute to the nature of the accounts, important to know the meaning \
    of the account balances.
    '''

    _name = "account.period.close"
    _inherit = 'account.period.close'
    _description = "Desoft account solution for Cuba companies"

    def check_close_module(self, cr, uid, subsystems={}, context=None):
        """
        Check if the the given modules are correct.

        @param modules:
        Tuples dictionary that contains the subsystem name as key and a tuple
        as value with two values:
        1- subsystem_state
        2- subsystem_problems_message
        e.g:
        {'subsystem_name':{period_id:['subsystem_state','subsystem_problems_message'],...}}

        @return:
        If at least one subsystem fails the period will not be balanced out and
        the return will be a tuples dictionary that contains the subsystem name
        as key and a tuple as value with two values:
        1- subsystem_state
        2- subsystem_problems_message
        e.g:
        {'subsystem_name':{period_id:['subsystem_state','subsystem_problems_message'],...}}

        """
        msg_cad = "You can not close the period with folowing depreciation accounting entries in draft state:\n"
        msg_cad_i = "You can not close the period without depreciation accounting entries for the folowing assets:\n"
        msg_cam = "You can not close the period with folowing assets movements in draft state:"
        msg_cami = "You can not close the period with folowing accounting entries in draft state:"
        a_amsg = "The debit or credit accounts does not match the balances in asset movements with the folowing accounts:"
        var_msg_cam = _(msg_cam)
        var_msg_cami = _(msg_cami)
        var_msg_cad = _(msg_cad)
        var_msg_cad_i = _(msg_cad_i)
        asset_array = []
        def check_asset_move(move_ids,context):
            msg_check_asset_move = ""
            msg_check_asset_move_i = ""
            for move in self.pool.get('df.asset.move').browse(cr,uid,move_ids):
                asset_array.append(move.account_asset_asset_id)
                if move.state =='draft':
                    if not msg_check_asset_move:
                        msg_check_asset_move = var_msg_cam + "\n"
                    msg_check_asset_move += " *" + move.emission_number + "\n"
                    # raise osv.except_osv(_('Warning !'), _('You can not close the period with assets movements in draft state.'))
                elif move.state == 'confirmed':
                # account_move_ids_period = self.pool.get('account.move').search(cr, uid,[('df_asset_move_id','=',move.id)])
                    for account_move in move.account_move_ids:
                        if account_move.state == 'draft':
                            if not msg_check_asset_move_i:
                                msg_check_asset_move_i = var_msg_cami
                            msg_check_asset_move_i += " *" + account_move.name + "\n"
                            # raise osv.except_osv(_('Warning !'), _('You can not close the period with accounting entries in draft state.'))
            if msg_check_asset_move != var_msg_cam:
                if msg_check_asset_move_i != var_msg_cami:
                    msg_check_asset_move += msg_check_asset_move_i
                return msg_check_asset_move
            else:
                return None

        def check_asset(asset_idss, context):
            msg_check_asset_depret = ""
            msg_check_asset_depret_i = ""
            for asset in  self.pool.get('account.asset.asset').browse(cr,uid,asset_idss):
                depreciation_lines_ids = self.pool.get('account.asset.depreciation.line').search(cr, uid,[('depreciation_date', '>=', period_month.date_start),
                                                                                                          ('depreciation_date', '<=', period_month.date_stop),
                                                                                                          ('asset_id','=',asset.id)])
                if depreciation_lines_ids:
                    lines= self.pool.get('account.asset.depreciation.line').browse(cr,uid,depreciation_lines_ids[0])
                    if lines.move_id:
                        if lines.move_id.state != 'posted':
                            if not msg_check_asset_depret:
                                msg_check_asset_depret = var_msg_cad + "\n"
                            msg_check_asset_depret += " *" + lines.move_id.name + "\n"
                            # raise osv.except_osv(_('Warning !'), _('You can not close the period with depreciation accounting entries in draft state.'))
                    else:
                        if not msg_check_asset_depret_i:
                            msg_check_asset_depret_i = var_msg_cad_i + "\n"
                        msg_check_asset_depret_i += " *" + lines.name + "\n"
                        # raise osv.except_osv(_('Warning !'), _('You can not close the period without depreciation accounting entries.'))

            if msg_check_asset_depret != var_msg_cad:
                if msg_check_asset_depret_i != var_msg_cad_i:
                    msg_check_asset_depret += msg_check_asset_depret_i
                return msg_check_asset_depret
            else:
                return None

        if context['active_ids']:

            asset_move_msg = ""
            asset_account_msg = ""
            period_moth_obj = self.pool.get('account.period')
            for period_month in period_moth_obj.browse(cr, uid, context['active_ids']):
                # period_moth =period_moth_obj.search(cr,uid,[('period_month','=',period_month.id),('close','=',True)])
                asset_array = []
                var = True
                move_ids = self.pool.get('df.asset.move').search(cr, uid,[('date', '>=', period_month.date_start),
                                                                          ('date', '<=', period_month.date_stop)])
                asset_move_msg = check_asset_move(move_ids,context)

                asset_idss = self.pool.get('account.asset.asset').search(cr, uid,[('state', '=', 'open')])
                if asset_idss and move_ids:
                    asset_move_msg += '\n\n' +check_asset(asset_idss, context)
                    res = {}
                    for ass in self.pool.get('account.asset.asset').browse(cr,uid,asset_idss):
                        mov_ass = self.pool.get('df.asset.move').search(cr, uid,[('account_asset_asset_id', '=', ass.id)])
                        for mov in self.pool.get('df.asset.move').browse(cr,uid,mov_ass):
                            # account_mov_ids = self.pool.get('account.move').search(cr, uid,[('df_asset_move_id', '=', mov.id)])
                            for account_m in mov.account_move_ids:#move_id
                                #account_move_lines_ids = self.pool.get('account.move.line').search(cr, uid,[('move_id', '=', account_m.id)])
                                for account_move_l in account_m.line_id:
                                    sub_deb =0
                                    sub_cred =0
                                    sub_deb+= account_move_l.debit
                                    sub_cred+= account_move_l.credit
                                    if not res.get(account_move_l.account_id.id, False):
                                        res[account_move_l.account_id.id] = {'debit': sub_deb, 'credit': sub_cred}
                                    else:
                                        res[account_move_l.account_id.id]['debit'] += sub_deb
                                        res[account_move_l.account_id.id]['credit'] += sub_cred

                        depret_lines_id = self.pool.get('account.asset.depreciation.line').search(cr, uid,[('asset_id', '=', ass.id)])
                        for dep in self.pool.get('account.asset.depreciation.line').browse(cr,uid,depret_lines_id):
                            # account_mov_ids = self.pool.get('account.move').search(cr, uid,[('move_id', '=', dep.move_)])
                            if dep.move_id:
                                # account_move_lines_ids = self.pool.get('account.move.line').search(cr, uid,[('move_id', '=', account_m.id)])
                                for account_move_l in dep.move_id.line_id:
                                    sub_deb =0
                                    sub_cred =0
                                    sub_deb+= account_move_l.debit
                                    sub_cred+= account_move_l.credit
                                    if not res.get(account_move_l.account_id.id, False):
                                        res[account_move_l.account_id.id] = {'debit': sub_deb, 'credit': sub_cred}
                                    else:
                                        res[account_move_l.account_id.id]['debit'] += sub_deb
                                        res[account_move_l.account_id.id]['credit'] += sub_cred

                    if res:
                        account_pool = self.pool.get('account.account')
                        for k, deb_cred in res.iteritems():
                            ac_inst = account_pool.browse(cr, uid, k)
                            if ac_inst.debit < deb_cred['debit'] or ac_inst.credit < deb_cred['credit']:
                                if not asset_account_msg:
                                    asset_account_msg = _(a_amsg) + "\n"
                                asset_account_msg += " *" + ac_inst.name + "\n"
                                # raise osv.except_osv(_('Warning !'), _('The debit or credit account:'+ac_inst.name+
                                #                                        ' does not match the balances in asset movements.'))

                if subsystems.get(_('Assets ')+':', False) and (asset_move_msg or asset_account_msg):
                    if period_month.id not in subsystems. \
                        get(_('Assets ')+':').iterkeys():
                        subsystems.get(_('Assets ')+':')[period_month.id] = \
                            [False, asset_move_msg + asset_account_msg]
                    # else:
                    #     subsystems.get('Asset')[period_month.id] = \
                    #         subsystems.get('Asset'). \
                    #             get(period_month.id)[1] +' '+ str(period_month.name)

                else:
                    if asset_move_msg or asset_account_msg:
                        subsystems[_('Assets ')+':'] = {period_month.id:\
                                                        [False, asset_move_msg + asset_account_msg]}

        return super(df_account_period_close, self).check_close_module(cr, uid, subsystems=subsystems, context=context)

df_account_period_close()


