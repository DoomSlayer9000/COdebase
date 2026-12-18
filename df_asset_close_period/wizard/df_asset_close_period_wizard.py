from osv import fields, osv
from openerp.tools.translate import _


class df_asset_close_period(osv.osv_memory):
    _name = "df_asset.close.period"
    _description = "Close Asset Period"

    _columns = {
        'type': fields.selection([('year', 'Year'),
                                         ('month', 'Month')], 'Period'),
        'period_month':fields.many2one('account.period', "Month"),
        'period_year':fields.many2one('account.fiscalyear', "Year"),
    }


    def acetp_close(self,cr,uid,ids,context=None):
        period = self.browse(cr,uid,ids[0],context=context)
        if period.type =='month':
            return self.close_period(cr, uid,period.period_month,context=None)
        elif period.type =='year':
            return self.close_year(cr,uid,period.period_year,context=None)


    def close_period(self, cr, uid,period_month, context=None):

       def check_asset_move(move_ids):
           for move in self.pool.get('df.asset.move').browse(cr,uid,move_ids):
               asset_array.append(move.account_asset_asset_id)
               if move.state =='draft':
                   raise osv.except_osv(_('Warning !'), _('You can not close the period with assets movements in draft state.'))
               elif move.state == 'confirmed':
                  # account_move_ids_period = self.pool.get('account.move').search(cr, uid,[('df_asset_move_id','=',move.id)])
                   for account_move in move.account_move_ids:
                       if account_move.state == 'draft':
                           raise osv.except_osv(_('Warning !'), _('You can not close the period with accounting entries in draft state.'))

       def check_asset(asset_idss):
           for asset in  self.pool.get('account.asset.asset').browse(cr,uid,asset_idss):
               depreciation_lines_ids = self.pool.get('account.asset.depreciation.line').search(cr, uid,[('depreciation_date', '>=', period_month.date_start),
                                                                                                         ('depreciation_date', '<=', period_month.date_stop),
                                                                                                         ('asset_id','=',asset.id)])
               lines= self.pool.get('account.asset.depreciation.line').browse(cr,uid,depreciation_lines_ids[0])
               if lines.move_id:
                   if lines.move_id.state != 'posted':
                       raise osv.except_osv(_('Warning !'), _('You can not close the period with depreciation accounting entries in draft state.'))
               else:
                   raise osv.except_osv(_('Warning !'), _('You can not close the period without depreciation accounting entries.'))


       #period = self.browse(cr,uid,ids[0],context=context)
       period_moth_obj = self.pool.get('df_asset.close.period.moth')
       period_moth =period_moth_obj.search(cr,uid,[('period_month','=',period_month.id),('close','=',True)])
       if not period_moth:
            asset_array = []
            var = True
            move_ids = self.pool.get('df.asset.move').search(cr, uid,[('date', '>=', period_month.date_start),
                                                                  ('date', '<=', period_month.date_stop)])
            check_asset_move(move_ids)
            asset_idss = self.pool.get('account.asset.asset').search(cr, uid,[('state', '=', 'open')])#preguntarrr eso a orlandoooo
            if asset_idss:
                check_asset(asset_idss)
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
                            raise osv.except_osv(_('Warning !'), _('The debit or credit account:'+ac_inst.name+
                                                                   ' does not match the balances in asset movements.'))

            period_moth_obj.create(cr,uid,{
                'type': 'month',
                'period_month': period_month.id,
                'close': True,
                })
            return {'type': 'ir.actions.act_window_close'}
       else:
            raise osv.except_osv(_('Warning !'), _('Este periodo ya esta ceradoo.'))


    def close_year(self,cr,uid,period_year,context=None):
        #type = self.browse(cr,uid,ids[0],context=context)
        for period in period_year.period_ids:
            self.close_period(cr,uid,period)
        return {'type': 'ir.actions.act_window_close'}









df_asset_close_period()

