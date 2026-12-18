# -*- coding: utf-8 -*-
##############################################################################
#
#    OpenERP, Open Source Management Solution
#    Copyright (C) 2004-2010 Tiny SPRL (<http://tiny.be>).
#
#    This program is free software: you can redistribute it and/or modify
#    it under the terms of the GNU Affero General Public License as
#    published by the Free Software Foundation, either version 3 of the
#    License, or (at your option) any later version.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#    GNU Affero General Public License for more details.
#
#    You should have received a copy of the GNU Affero General Public License
#    along with this program.  If not, see <http://www.gnu.org/licenses/>.
#
##############################################################################

import time
from report import report_sxw

class df_asset_inventory(report_sxw.rml_parse):
    def __init__(self, cr, uid, name, context):
        super(df_asset_inventory, self).__init__(cr, uid, name,
                                                 context=context)
        self.localcontext.update({
            'time': time,
            'get_asset_area':self._get_asset_area,
            'get_amount':self._get_amount,
            'get_total_purchase':self._get_total_purchase,
            'get_total_dep_amount':self._get_total_dep_amount

        })


    def _get_asset_area(self,area):
        asset_ids = self.pool.get('account.asset.asset').search(self.cr, self.uid,[('area','=',area.id)])
        return self.pool.get('account.asset.asset').read(self.cr, self.uid, asset_ids, [])

    def _get_total_purchase(self,asset):
        total_purchase=0
        for ass in asset:
            total_purchase += ass['purchase_value']
        return total_purchase

    def _get_total_dep_amount(self,asset_list):
        total_dep_amount = 0
        for ass in asset_list:
            total = self._get_amount(ass['id'])
            total_dep_amount += total
        return total_dep_amount

    def _get_amount(self,asset):
        asset_obj = self.pool.get('account.asset.asset').browse(self.cr,self.uid,asset)
        dep_sum = 0.0

        for dep in asset_obj.depreciation_line_ids:
            if dep.move_id.state == 'posted':
                dep_sum += dep.amount
        return dep_sum





report_sxw.report_sxw(
    'report.list_by_area_fixed_asset',
    'df.asset.inventory',
    'df_asset_inventory/report/df_asset_fixed_inventory.rml',
    parser=df_asset_inventory

)
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:

