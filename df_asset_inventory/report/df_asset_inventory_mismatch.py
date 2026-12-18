import time
from report import report_sxw
from openerp.tools.translate import _
from osv import osv

class df_asset_inventory_mismatch(report_sxw.rml_parse):
    def __init__(self, cr, uid, name, context):
        super(df_asset_inventory_mismatch, self).__init__(cr, uid, name,context=context)

        if context.get('active_ids', False):
            cont = 0

            inventorys = self.pool.get('df.asset.inventory').browse(self.cr, self.uid,context.get('active_ids'))
            rsul_arr = []
            general_diff = []
            for inv in inventorys:
                asset_ids = self.pool.get('account.asset.asset').search(self.cr, self.uid,[('area', '=', inv.area.id)])
                diff = [a for a in asset_ids if a not in (tuple([y for y in ([l.asset_id.id for l in inv.asset_inventory_line_id])]))]

                if  diff:
                    general_diff+=diff
            if not general_diff:
                raise osv.except_osv(_('Information'), _('There is no mismatch with the inventory.'))


        self.localcontext.update({
            'time': time,
            'get_assets_inventory': self._get_assets_inventory,
            'get_total_amount':self._get_total_amount,
            'get_total_value':self._get_total_value,
            'get_total_dep_amount':self._get_total_dep_amount
            })
    def _get_total_amount(self,asset):
        asset_obj = self.pool.get('account.asset.asset').browse(self.cr,self.uid,asset)
        dep_sum = 0.0

        for dep in asset_obj.depreciation_line_ids:
            if dep.move_id.state == 'posted':
                dep_sum += dep.amount
        return dep_sum

    def _get_assets_inventory(self, inventory_lines):
        """
         This method is used when a single asset is selected or when several.
        :param objetAssets:
        :return: List of account.asset.asset objects.
        """
        listIds_asset = []
        total_value =0
        total_amount =0

        asset_ids = self.pool.get('account.asset.asset').search(self.cr, self.uid,[('area','=',inventory_lines[0].inventory_id.area.id)])
        for ass in self.pool.get('account.asset.asset').browse(self.cr, self.uid,asset_ids):
            var = False
            for inv in inventory_lines:
                if ass.id == inv.asset_id.id:
                    var = True
            if not var:
                listIds_asset.append(ass.id)
        #asset_array = self.pool.get('account.asset.asset').read(self.cr, self.uid, listIds_asset, [])
        #ass_iftt = self.pool.get('account.asset.asset').browse(self.cr, self.uid,listIds_asset)
        return self.pool.get('account.asset.asset').read(self.cr, self.uid, listIds_asset, [])
        #return listIds_asset

    def _get_total_value(self,asset_list):
        total_purchase=0
        for ass in asset_list:
            total_purchase += ass['purchase_value']
        return total_purchase

    def _get_total_dep_amount(self,asset_list):
        total_dep_amount = 0
        for ass in asset_list:
            total = self._get_total_amount(ass['id'])
            total_dep_amount += total
        return total_dep_amount



report_sxw.report_sxw('report.inventory_mismatch','df.asset.inventory',
                      'addons/df_asset_inventory/report/df_asset_inventory_mismatch.rml',parser=df_asset_inventory_mismatch)
