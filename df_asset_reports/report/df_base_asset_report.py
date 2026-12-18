import time

from openerp.tools.translate import _

from report import report_sxw
from osv import osv

"""
class df_asset_by_area_report(report_sxw.rml_parse):
    def __init__(self, cr, uid, name, context):
        super(df_asset_by_area_report, self).__init__(cr, uid, name, context=context)
        if context.get('active_ids', False):

            general_report_pool = self.pool.get('df_asset.general.reports')
            wizobj = general_report_pool.browse(self.cr, self.uid, context.get('active_ids', False)[0])
            asset_pool = self.pool.get('account.asset.asset')
            company_id = self.pool.get('res.company')._company_default_get(self.cr, self.uid, 'account.asset.asset')

            domain_asset = [('company_id','=',company_id)]

            if wizobj.area:
                domain_asset.append(('area', '=', wizobj.area.id))

            asset_ids = asset_pool.search(self.cr, self.uid, domain_asset)

            if len(asset_ids) == 0:
                raise osv.except_osv(_('Information'), _('Not exists any registered asset.'))
            else:

                asset_check = {}
                depreciation_lin_obj = self.pool.get('account.asset.depreciation.line')
                for a in self.pool.get('account.asset.asset').browse(cr,uid,asset_ids,context=context):
                    domain_depreciation = [('asset_id','=',a.id)]
                    depreciation_ids = depreciation_lin_obj.search(self.cr, self.uid, domain_depreciation)
                    depreciation_objs = depreciation_lin_obj.browse(cr, uid, depreciation_ids, context)
                    for d in depreciation_objs:
                        if d.move_id.state == 'posted':
                            asset_check[a.id] = True
                            break
                if not len(asset_check):
                    raise osv.except_osv(_('Information'), _('The depreciations are not accounted for.'))

        # company_id = self.pool.get('res.company')._company_default_get(self.cr, self.uid, 'account.asset.asset')
        # asset_ids = self.pool.get('account.asset.asset').search(cr,uid,[('company_id','=',company_id)])
        # if len(asset_ids) == 0:
        #     raise osv.except_osv(_('Information'),
        #                  _('Not exists any registered asset.'))
        # asset_check = {}
        # depreciation_lin_obj = self.pool.get('account.asset.depreciation.line')
        # for a in self.pool.get('account.asset.asset').browse(cr,uid,asset_ids,context=context):
        #     depreciation_line_ids = depreciation_lin_obj.search(cr, uid,[('asset_id', '=', a.id)])
        #     depreciation_objs = depreciation_lin_obj.browse(cr, uid, depreciation_line_ids, context)
        #     for d in depreciation_objs:
        #         if d.move_id.state == 'posted':
        #             asset_check[a.id] = True
        #             break

        # if not len(asset_check):
        #     raise osv.except_osv(_('Information'), _('The depreciations are not accounted for.'))

        self.localcontext.update({
            'time': time,
            'get_entity': self._get_entity,
            'amount_of_active': self._amount_of_active,
            'get_assets': self._get_assets,
            'get_area': self._get_area,
            'get_sum': self._get_sum,
            'get_total': self._get_total,
            'get_company_reeup': self._get_company_reeup,
            'get_company_nae': self._get_company_nae
        })
        self.id_obj = {}

    def _amount_of_active(self):
        """"""
        This method returns the number of selected assets that have the parameter receiver_name.
        :param selected_assets:
        :return:                """"""
        # cant = 0
        # condition = self.pool.get('account.asset.asset')
        condition = self.pool.get('account.asset.asset').search(self.cr, self.uid, [])
        str_result = {}
        if len(condition) == 1:
            str_result['name'] = 'one'
        if len(condition) > 1:
            str_result['name'] = 'more'
        return str_result

    def _get_entity(self):
        """"""
         This method returns the entity for a single asset.
         :param asset_object:
         :return:
        """"""
        company_id = self.pool.get('res.company')._company_default_get(self.cr, self.uid, 'account.asset.asset')
        if company_id:
            return self.pool.get('res.company').browse(self.cr, self.uid, company_id).name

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

    def _get_assets(self,area, wizobj):
        """"""
         This method is used when a single asset or when several.
        :param objetAssets:
        :return: List of account.asset.asset objects.
        """"""
        # REVISAR ESTA FUNCION LA SITUACION DE LA COMPROBACION DE LAS AREAS!!!
        wizobj= wizobj[0]
        asset_pool = self.pool.get('account.asset.asset')
        company_id = self.pool.get('res.company')._company_default_get(self.cr, self.uid, 'account.asset.asset')

        domain_asset = [('company_id','=',company_id)]

        if wizobj.area:
            domain_asset.append(('area', '=', wizobj.area.id))

        asset_ids = asset_pool.search(self.cr, self.uid, domain_asset)
        # asset_obj = self.pool.get('account.asset.asset')
        # company_id = self.pool.get('res.company')._company_default_get(self.cr, self.uid, 'account.asset.asset')
        # asset_ids = asset_obj.search(self.cr, self.uid,[('company_id','=',company_id)])
        asset_check = {} #los k estan posteados
        asset_data = [] #lo k se imprime
        depreciation_lin_obj = self.pool.get('account.asset.depreciation.line')
        for a in self.pool.get('account.asset.asset').browse(self.cr, self.uid, asset_ids):
            if a.area.id == area:
                depreciation_line_ids = depreciation_lin_obj.search(self.cr, self.uid,[('asset_id', '=', a.id)])
                depreciation_objs = depreciation_lin_obj.browse(self.cr, self.uid, depreciation_line_ids) #obtengo los objetos de las lineas de depreciaciond el activo
                data_temp = {}
                data_temp = asset_pool.read(self.cr, self.uid, a.id, [])
                dep_sum = 0
                for d in depreciation_objs:
                    if d.move_id.state == 'posted':
                        asset_check[a.id] = True
                        dep_sum += d.amount

                if asset_check.get(a.id, False):
                    data_temp['amount'] = dep_sum
                    asset_data.append(data_temp)


        return asset_data

    def check_move_posted_area(self, area, wizobj):
        wizobj= wizobj[0]
        asset_pool = self.pool.get('account.asset.asset')
        company_id = self.pool.get('res.company')._company_default_get(self.cr, self.uid, 'account.asset.asset')

        domain_asset = [('company_id','=',company_id)]

        if wizobj.area:
            domain_asset.append(('area', '=', wizobj.area.id))

        asset_ids = asset_pool.search(self.cr, self.uid, domain_asset)
        # asset_obj = self.pool.get('account.asset.asset')
        # company_id = self.pool.get('res.company')._company_default_get(self.cr, self.uid, 'account.asset.asset')
        # asset_ids = asset_obj.search(self.cr, self.uid,[('company_id','=',company_id)])
        asset_check = {} #los k estan posteados
        asset_data = [] #lo k se imprime
        depreciation_lin_obj = self.pool.get('account.asset.depreciation.line')
        for a in self.pool.get('account.asset.asset').browse(self.cr, self.uid, asset_ids):
            if a.area.id == area:
                depreciation_line_ids = depreciation_lin_obj.search(self.cr, self.uid,[('asset_id', '=', a.id)])
                depreciation_objs = depreciation_lin_obj.browse(self.cr, self.uid, depreciation_line_ids) #obtengo los objetos de las lineas de depreciaciond el activo
                data_temp = {}
                data_temp = asset_pool.read(self.cr, self.uid, a.id, [])
                dep_sum = 0
                for d in depreciation_objs:
                    if d.move_id.state == 'posted':
                        asset_check[a.id] = True
                        dep_sum += d.amount

                if asset_check.get(a.id, False):
                    return True


        return False

    def _get_sum(self,area, wizobj):
        """"""
         This method is used when a single asset or when several.
        :param objetAssets:
        :return: List of account.asset.asset objects.
        """"""
        asset = self._get_assets(area, wizobj)
        dep_sum = 0
        purc_sum = 0
        for a in asset:
            dep_sum += a['amount']
            purc_sum += a['purchase_value']


        return [dep_sum, purc_sum]

    def _get_total(self, wizobj):
        """"""
         This method is used when a single asset or when several.
        :param objetAssets:
        :return: List of account.asset.asset objects.
        """"""
        areas = self._get_area(wizobj)
        dep_total = 0
        purc_total = 0

        for resp in areas:
            sum = self._get_sum(resp.id, wizobj)
            dep_total += sum[0]
            purc_total += sum[1]

        return [dep_total, purc_total]

    def _get_area(self,wizobj):

        """"""
        This method returns the entity for several assets.
        :param asset_object:
        :return:
        """"""
        area_res = []
        asset_obj = self.pool.get('account.asset.asset')
        company_id = self.pool.get('res.company')._company_default_get(self.cr, self.uid, 'account.asset.asset')
        asset_ids = asset_obj.search(self.cr, self.uid,[('company_id','=',company_id)])
        area_check = {}
        for ass in asset_obj.browse(self.cr,self.uid, asset_ids):
            if ass.area and area_check.get(ass.area.id, False) == False:
                if not wizobj[0].area:
                    if self.check_move_posted_area(ass.area.id, wizobj):
                        area_res.append(ass.area)
                        area_check[ass.area.id] = True
                else:
                    if wizobj[0].area.id== ass.area.id:
                        if self.check_move_posted_area(ass.area.id, wizobj):
                            area_res.append(ass.area)
                            area_check[ass.area.id] = True
                            break
        return area_res

report_sxw.report_sxw('report.assets_by_responsibility_area', 'df_asset.general.reports',
                      'addons/df_asset_reports/report/df_asset_by_area_report.rml', parser=df_asset_by_area_report,
                      header=False)
"""
