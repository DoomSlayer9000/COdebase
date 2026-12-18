import time

from openerp.tools.translate import _

from report import report_sxw
from osv import osv


class df_assets_building_report(report_sxw.rml_parse):

    def __init__(self, cr, uid, name, context):
        super(df_assets_building_report, self).__init__(cr, uid, name, context=context)

        asset_pool = self.pool.get('account.asset.asset')
        asset_category_pool = self.pool.get('account.asset.category')
        cat = asset_category_pool.search(self.cr,self.uid,[('code','=','01')])
        if cat:
            asset_ids = asset_pool.search(self.cr,self.uid,[('category_id','=',cat[0])])
            #arr_asset_id.append(asset_ids)
            if len(asset_ids) == 0:
                raise osv.except_osv(_('Information'), _('Not exists any registered asset.'))
            else:
                move_asset_pool = self.pool.get('df.asset.move')
                move_ids = move_asset_pool.search(self.cr,self.uid,[('state','=','confirmed'),('account_asset_asset_id','in',tuple(asset_ids))])
                if not move_ids:
                    raise osv.except_osv(_('Information'), _('Not exists any registered sub-ledger asset.'))

                asset_check = {}
                for a in move_asset_pool.browse(cr,uid,move_ids,context=context):
                    for movc in a.account_move_ids:
                        if movc.state == 'draft':
                            asset_check[a.id] = True

                if len(asset_check) >= len(move_ids):
                    raise osv.except_osv(_('Information'), _('Not exists any registered sub-ledger asset.'))

        self.localcontext.update({
            'time': time,
            'get_assets': self._get_assets,
            'get_company_reeup': self._get_company_reeup,
            'get_company_nae': self._get_company_nae
            })
        self.id_obj = {}


    def _get_entity(self):
        """
         This method returns the entity for a single asset.
         :param asset_object:
         :return:
         """
        mov_asset_ids = []
        name = ""
        mov_ids = self.pool.get('df.asset.move').search(self.cr,self.uid,[])
        arr_asset_id = []
        cant = 0
        for mov in self.pool.get('df.asset.move').browse(self.cr,self.uid,mov_ids):
            if mov.asset_move_category_id.code == '22':
                arr_asset_id.append(mov.account_asset_asset_id.id)
        for asset in self.pool.get('account.asset.asset').browse(self.cr,self.uid,arr_asset_id):
            mov_category_id = self.pool.get('df.asset.move.category').search(self.cr,self.uid,[('code','=','13')])
            mov_asset_ids = self.pool.get('df.asset.move').search(self.cr,self.uid,[('account_asset_asset_id','=',asset.id),('asset_move_category_id','=',mov_category_id[0])])
            if len(mov_asset_ids) != 0 or asset.old_purchase_value < asset.purchase_value:
                if asset.company_id.name:
                    name = asset.company_id.name
        if name:
            return name
        return '_'

    def _get_company_reeup(self):
        '''
        Function _get_company_reeup: Returns the company's REEUP code.
        @param self: the self object of class Python
        @return: Returns the company's REEUP code.
        '''
        company_id = self.pool.get('res.company')._company_default_get(self.cr, self.uid, 'account.asset.asset')
        if company_id:
            return self.pool.get('res.company').browse(self.cr, self.uid, company_id).reup_code

        return ''

    def _get_company_nae(self):
        '''
        Function _get_company_nae: Returns the company's NAE.
        @param self: the self object of class Python
        @return: Returns the company's NAE.
        '''
        company_id = self.pool.get('res.company')._company_default_get(self.cr, self.uid, 'account.asset.asset')
        if company_id:
            return self.pool.get('res.company').browse(self.cr, self.uid, company_id).nae

        return ''

    def _get_assets(self, datas):

        mov_asset_ids = []
        arr_asset_id = []
        name = ""

        cat = self.pool.get('account.asset.category').search(self.cr,self.uid,[('code','=','01')])
        if cat:
            company_id = self.pool.get('res.company')._company_default_get(self.cr, self.uid, 'account.asset.asset')
            if datas[0].area or datas[0].category_id:
                domain = [('category_id','=',cat[0]), ('company_id','=',company_id)]
                if datas[0].area:
                    domain.append(('area', '=', datas[0].area.id))

                if datas[0].category_id:
                    domain.append(('category_id', '=', datas[0].category_id.id))

                asset_ids = self.pool.get('account.asset.asset').search(self.cr, self.uid, domain)


                move_asset_pool = self.pool.get('df.asset.move')
                move_ids = move_asset_pool.search(self.cr, self.uid, [('state','=','confirmed'),('account_asset_asset_id','in',tuple(asset_ids))])
                if move_ids:

                    asset_check = {}
                    for a in move_asset_pool.browse(cr,uid,move_ids,context=context):
                        for movc in a.account_move_ids:
                            if movc.state == 'posted':
                                asset_check[a.id] = True
                                break


            #arr_asset_id.append(asset_ids)

        return self.pool.get('account.asset.asset').read(self.cr, self.uid, asset_ids, [])


