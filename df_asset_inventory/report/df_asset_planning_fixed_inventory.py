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
from tools.translate import _
from datetime import datetime


class df_asset_planning_fixed_inventory(report_sxw.rml_parse):
    def __init__(self, cr, uid, name, context):
        super(df_asset_planning_fixed_inventory, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
            'time': time,
            'get_area_name': self._get_area_name,
            'get_total_period': self._get_total_period,
            'get_total_area': self._get_total_area,
            'get_date': self._get_date,
            'get_entity': self._get_entity,
            'get_total_trimestre': self._get_total_trimestre,
            'get_total_mensual': self._get_total_mensual,
            'get_name_employee': self._get_name_employee,
            'get_check_general': self._get_check_general,
            'get_total_check_general': self._get_total_check_general,
            # 'get_name_approve': self._get_name_approve,
            # 'get_name_reviewed': self._get_name_reviewed,
            #'get_assets': self._get_assets,
            #'get_company_reeup': self._get_company_reeup,
            #'get_company_nae': self._get_company_nae,

        })

    def _get_entity(self):
        """
         This method returns the entity for a single asset.
         :param asset_object:
         :return:
         """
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

    def _get_area_name(self, planing):
        if planing.check_general or planing.df_asset_planning_line_ids:
            areas_ids = self.pool.get('df.resp.area').search(self.cr, self.uid,[('total_assets_area','!=',0)])
        #for lines in planning_line:
            #for line_area in lines.planning_line_area_ids:
                #areas_ids.append(line_area.area.id)
            return self.pool.get('df.resp.area').read(self.cr, self.uid, areas_ids)
        return ''

    def _get_area_code(self, planning_line):
        areas_ids = []
        for lines in planning_line:
            for line_area in lines.planning_line_area_ids:
                areas_ids.append(line_area.area.id)
        return self.pool.get('df.resp.area').read(self.cr, self.uid, areas_ids)

    def _get_total_period(self, planning_line, area):
        result={'enero':0,
               'febrero': 0,
               'marzo': 0,
               'abril': 0,
               'mayo': 0,
               'junio': 0,
               'julio': 0,
               'agosto': 0,
               'septiembre': 0,
               'octubre': 0,
               'noviembre': 0,
               'diciembre': 0,
                }
        sum_trimestre1=0
        sum_trimestre2=0
        sum_trimestre3=0
        sum_trimestre4=0
        result['sum_trimestre1']= sum_trimestre1
        result['sum_trimestre2']= sum_trimestre2
        result['sum_trimestre3']= sum_trimestre3
        result['sum_trimestre4']= sum_trimestre4
        #result = {}
        asset_res = []
        if planning_line:
            for lines in planning_line:
                for area1 in lines.planning_line_area_ids:
                    if area1.area.id == area['id']:
                        if lines.month.number == '01':
                            result['enero'] = int(area1.checked_asset_area)
                            sum_trimestre1+= int(area1.checked_asset_area)
                        elif lines.month.number == '02':
                            result['febrero'] = int(area1.checked_asset_area)
                            sum_trimestre1+=int(area1.checked_asset_area)
                        elif lines.month.number == '03':
                            result['marzo']= int(area1.checked_asset_area)
                            sum_trimestre1+=int(area1.checked_asset_area)
                        elif lines.month.number == '04':
                            result['abril'] = int(area1.checked_asset_area)
                            sum_trimestre2+= int(area1.checked_asset_area)
                        elif lines.month.number == '05':
                            result['mayo'] = int(area1.checked_asset_area)
                            sum_trimestre2+= int(area1.checked_asset_area)
                        elif lines.month.number == '06':
                            result['junio'] = int(area1.checked_asset_area)
                            sum_trimestre2+= int(area1.checked_asset_area)
                        elif lines.month.number == '07':
                            result['julio'] = int(area1.checked_asset_area)
                            sum_trimestre3+= int(area1.checked_asset_area)
                        elif lines.month.number == '08':
                            result['agosto'] = int(area1.checked_asset_area)
                            sum_trimestre3+= int(area1.checked_asset_area)
                        elif lines.month.number == '09':
                            result['septiembre'] = int(area1.checked_asset_area)
                            sum_trimestre3+= int(area1.checked_asset_area)
                        elif lines.month.number == '10':
                            result['octubre'] = int(area1.checked_asset_area)
                            sum_trimestre4+= int(area1.checked_asset_area)
                        elif lines.month.number == '11':
                            result['noviembre'] = int(area1.checked_asset_area)
                            sum_trimestre4+= int(area1.checked_asset_area)
                        elif lines.month.number == '12':
                            result['diciembre'] = int(area1.checked_asset_area)
                            sum_trimestre4+= int(area1.checked_asset_area)
                    result['sum_trimestre1']= sum_trimestre1
                    result['sum_trimestre2']= sum_trimestre2
                    result['sum_trimestre3']= sum_trimestre3
                    result['sum_trimestre4']= sum_trimestre4
                    asset_res.append(result)
        return result

    def _get_total_trimestre(self, planning_line):
        sum_trimestre1=0
        sum_trimestre2=0
        sum_trimestre3=0
        sum_trimestre4=0
        result = {}
        asset_res = []
        if planning_line:
            for lines in planning_line:
                #for area1 in lines.planning_line_area_ids:
                    #if area1.area.id == area['id']:
                if lines.month.number == '01':
                    sum_trimestre1+= lines.total_asset_period
                elif lines.month.number == '02':
                    sum_trimestre1+= lines.total_asset_period
                elif lines.month.number == '03':
                    sum_trimestre1+= lines.total_asset_period
                elif lines.month.number == '04':
                    sum_trimestre2+= lines.total_asset_period
                elif lines.month.number == '05':
                    sum_trimestre2+= lines.total_asset_period
                elif lines.month.number == '06':
                    sum_trimestre2+= lines.total_asset_period
                elif lines.month.number == '07':
                   sum_trimestre3+= lines.total_asset_period
                elif lines.month.number == '08':
                    sum_trimestre3+= lines.total_asset_period
                elif lines.month.number == '09':
                    sum_trimestre3+= lines.total_asset_period
                elif lines.month.number == '10':
                    sum_trimestre4+= lines.total_asset_period
                elif lines.month.number == '11':
                    sum_trimestre4+= lines.total_asset_period
                elif lines.month.number == '12':
                    sum_trimestre4+= lines.total_asset_period
                result['sum_trimestre1']= sum_trimestre1
                result['sum_trimestre2']= sum_trimestre2
                result['sum_trimestre3']= sum_trimestre3
                result['sum_trimestre4']= sum_trimestre4
                asset_res.append(result)
        return result

    def _get_total_mensual(self, planning_line):
        enero=0
        febrero=0
        marzo=0
        abril=0
        mayo=0
        junio=0
        julio=0
        agosto=0
        septiembre=0
        octubre=0
        noviembre=0
        diciembre=0
        result = {}
        asset_res = []
        if planning_line:
            for lines in planning_line:
                #for area1 in lines.planning_line_area_ids:
                    #if area1.area.id == area['id']:
                if lines.month.number == '01':
                    enero+= lines.total_asset_period
                elif lines.month.number == '02':
                    febrero+= lines.total_asset_period
                elif lines.month.number == '03':
                    marzo+= lines.total_asset_period
                elif lines.month.number == '04':
                    abril+= lines.total_asset_period
                elif lines.month.number == '05':
                    mayo+= lines.total_asset_period
                elif lines.month.number == '06':
                    junio+= lines.total_asset_period
                elif lines.month.number == '07':
                   julio+= lines.total_asset_period
                elif lines.month.number == '08':
                    agosto+= lines.total_asset_period
                elif lines.month.number == '09':
                    septiembre+= lines.total_asset_period
                elif lines.month.number == '10':
                    octubre+= lines.total_asset_period
                elif lines.month.number == '11':
                    noviembre+= lines.total_asset_period
                elif lines.month.number == '12':
                    diciembre+= lines.total_asset_period
        result['enero']= enero
        result['febrero']= febrero
        result['marzo']= marzo
        result['abril']= abril
        result['mayo']= mayo
        result['junio']= junio
        result['julio']= julio
        result['agosto']= agosto
        result['septiembre']= septiembre
        result['octubre']= octubre
        result['noviembre']= noviembre
        result['diciembre']= diciembre
        asset_res.append(result)
        return result

    def _get_total_area(self, result, result1):
        #asset_ids = self.pool.get('account.asset.asset').search(self.cr, self.uid, [('area', '=', area['id'])])
        if result or result1:
            total = result['sum_trimestre1'] + result['sum_trimestre2'] + result['sum_trimestre3'] + result['sum_trimestre4'] \
                    + result1['sum_trimestre_general1'] + result1['sum_trimestre_general2'] \
                    + result1['sum_trimestre_general3'] + result1['sum_trimestre_general4']
        #return len(asset_ids)
            return total
        return ''

    def _get_date(self):
        result = {}
        result['year'] = datetime.now().year
        result['month'] = datetime.now().month
        result['day'] = datetime.now().day
        return result

    def _get_name_employee(self, employee):
        if employee:
            return self.pool.get('hr.employee').browse(self.cr, self.uid, employee.id).full_name
        else:
            return ''

    def _get_check_general(self, check_general, area):
        #check_general_obj = self.pool.get('df.month.planning').browse(self.cr, self.uid, check_general)
        enero=0
        febrero=0
        marzo=0
        abril=0
        mayo=0
        junio=0
        julio=0
        agosto=0
        septiembre=0
        octubre=0
        noviembre=0
        diciembre=0
        result = {}
        asset_res = []
        if check_general.number == '01':
            enero+= area['total_assets_area']
        elif check_general.number == '02':
            febrero+= area['total_assets_area']
        elif check_general.number == '03':
            marzo+= area['total_assets_area']
        elif check_general.number == '04':
            abril+= area['total_assets_area']
        elif check_general.number == '05':
            mayo+= area['total_assets_area']
        elif check_general.number == '06':
            junio+= area['total_assets_area']
        elif check_general.number == '07':
           julio+= area['total_assets_area']
        elif check_general.number == '08':
            agosto+= area['total_assets_area']
        elif check_general.number == '09':
            septiembre+= area['total_assets_area']
        elif check_general.number == '10':
            octubre+= area['total_assets_area']
        elif check_general.number == '11':
            noviembre+= area['total_assets_area']
        elif check_general.number == '12':
            diciembre+= area['total_assets_area']
        result['enero']= enero
        result['febrero']= febrero
        result['marzo']= marzo
        result['sum_trimestre_general1'] = enero + febrero + marzo
        result['abril']= abril
        result['mayo']= mayo
        result['junio']= junio
        result['sum_trimestre_general2'] = abril + mayo + junio
        result['julio']= julio
        result['agosto']= agosto
        result['septiembre']= septiembre
        result['sum_trimestre_general3'] = julio + agosto + septiembre
        result['octubre']= octubre
        result['noviembre']= noviembre
        result['diciembre']= diciembre
        result['sum_trimestre_general4'] = octubre + noviembre + diciembre
        asset_res.append(result)
        return result

    def _get_total_check_general(self, check_general):
        enero=0
        febrero=0
        marzo=0
        abril=0
        mayo=0
        junio=0
        julio=0
        agosto=0
        septiembre=0
        octubre=0
        noviembre=0
        diciembre=0
        result = {}
        asset_res = []
        areas_ids = self.pool.get('df.resp.area').search(self.cr, self.uid,[('total_assets_area','!=',0)])
        if areas_ids:
            for area in self.pool.get('df.resp.area').read(self.cr, self.uid, areas_ids):
                if check_general.number == '01':
                    enero+= area['total_assets_area']
                elif check_general.number == '02':
                    febrero+= area['total_assets_area']
                elif check_general.number == '03':
                    marzo+= area['total_assets_area']
                elif check_general.number == '04':
                    abril+= area['total_assets_area']
                elif check_general.number == '05':
                    mayo+= area['total_assets_area']
                elif check_general.number == '06':
                    junio+= area['total_assets_area']
                elif check_general.number == '07':
                   julio+= area['total_assets_area']
                elif check_general.number == '08':
                    agosto+= area['total_assets_area']
                elif check_general.number == '09':
                    septiembre+= area['total_assets_area']
                elif check_general.number == '10':
                    octubre+= area['total_assets_area']
                elif check_general.number == '11':
                    noviembre+= area['total_assets_area']
                elif check_general.number == '12':
                    diciembre+= area['total_assets_area']
        result['enero']= enero
        result['febrero']= febrero
        result['marzo']= marzo
        result['sum_trimestre_general1'] = enero + febrero + marzo
        result['abril']= abril
        result['mayo']= mayo
        result['junio']= junio
        result['sum_trimestre_general2'] = abril + mayo + junio
        result['julio']= julio
        result['agosto']= agosto
        result['septiembre']= septiembre
        result['sum_trimestre_general3'] = julio + agosto + septiembre
        result['octubre']= octubre
        result['noviembre']= noviembre
        result['diciembre']= diciembre
        result['sum_trimestre_general4'] = octubre + noviembre + diciembre
        asset_res.append(result)
        return result









report_sxw.report_sxw('report.df_asset_planning_fixed_inventory', 'df.asset.planning',
                      'addons/df_asset_inventory/report/df_asset_planning_fixed_inventory.rml',
                      parser=df_asset_planning_fixed_inventory, header=False)


# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:

