# -*- coding: utf-8 -*-
from cookielib import domain_match
from osv import osv, fields,orm
from tools.translate import _
from datetime import datetime
from datetime import datetime


class df_asset_area(osv.osv):
    _name = "df.resp.area"
    _inherit = 'df.resp.area'

    def total(self, cr, uid, ids, field, arg, context=None):
        res = {}
        for area in self.browse(cr, uid, ids, context=context):
            asset = self.pool.get('account.asset.asset').search(cr, uid, [('area', '=', area.id)])
            res[area.id] = len(asset)

        return res

    _columns = {
        'total_assets': fields.function(total, type='integer', method=True),
        'total_assets_area': fields.integer('total'),
    }


df_asset_area()


class df_asset_planning(osv.osv):
    _name = 'df.asset.planning'
    _description = "Physical Inventory Planning"
    _rec_name = 'total_asset'

    # def total_asset(self,cr, uid, ids, field, arg, context=None):
    #     res = {}
    #     asset_ids = self.pool.get('account.asset.asset').search(cr, uid, [('area', '!=', False)])
    #     for planning in self.browse(cr, uid, asset_ids, context=context):
    #             res[planning.id] = len(asset_ids)
    #     #cant= len(asset_ids)
    #     return res

    def total_asset(self,cr, uid, ids, context=None):
        asset_ids = self.pool.get('account.asset.asset').search(cr, uid, [('state', '=', 'open')])
        cant = len(asset_ids)
        return cant

    def get_domain_planning(self, cr, uid, ids, name, args, context=None):
        res = {}
        employee_id = self.pool.get('hr.employee').search(cr, uid, [('user_id', '=', uid)], context=context)
        #res = super(df_asset_move,self).get_move_piking(cr, uid, ids, name, args, context=None)
        #account_move_obj = self.pool.get('account.move')
        for line in self.browse(cr, uid, ids, context=context):
            #res[line.id] = asset_ids
            #if line.who_elaborate_planning:
            res[line.id] = employee_id
        return res

    _columns = {
        'total_asset': fields.integer('Total Asset'),#fields.function(total_asset, method=True, type='integer', string='Total Asset', store=True),
        'percent': fields.integer('Percent', required=True, help='Percent that represents the total assets to check.',readonly=True, states={'draft':[('readonly', False)]}),
        'total_representation': fields.float('Total asset to check', required=True,help='Quantity of fixed asset to check monthly.'),
        'df_asset_planning_line_ids': fields.one2many('df.asset.planning.line', 'asset_planning_id', 'Monthly Planning', readonly=True, states={'draft':[('readonly', False)]}),
        #'fiscal_year_id': fields.many2one('account.fiscalyear', 'Fiscal Year', required=True, domain=[('date_start','>',datetime.now().strftime('%Y-%m-%d'))],readonly=True, states={'draft':[('readonly',False)]}),
        'check_general': fields.many2one('df.month.planning','Month', help='Choose the month to check all asset.', readonly=True, states={'draft':[('readonly', False)]}),
        #'check_general': fields.many2one('account.period','Period',help='Choose the period to make the planning.', readonly=True,states={'draft':[('readonly',False)]}),
        'state': fields.selection([('draft', 'Draft'), ('confirmed', 'Confirmed')], 'State'),
        'year': fields.integer('Year', help='Year in which will be made the physical inventory planning.', readonly=True, states={'draft':[('readonly',False)]}),
        'who_approve_planning': fields.many2one('hr.employee', 'Approved by', readonly=True,states={'draft':[('readonly',False)]}),
        'who_elaborate_planning': fields.many2one('hr.employee', 'Elaborated by', readonly=True, states={'draft':[('readonly',False)]}, domain="[('id','in',domain_planning)]"),
        'who_revise_planning': fields.many2one('hr.employee', 'Revised by', readonly=True, states={'draft':[('readonly',False)]}),
        'domain_planning': fields.function(get_domain_planning, type='text', store=False),
        'company_id': fields.many2one('res.company', 'Company', readonly=True),
        }

    def on_change_porcent(self, cr, uid, ids, total_asset, percent, context=None):
        res = {'value': {}}
        if percent:
            res['value'] = {'total_representation': (total_asset * percent)/100,}
        return res
    #def on_change_check_general(self,cr, uid, ids, check_general, context=None):
    #    res = {'value':{}}
    #    if percent:
    #        res['value'] = {'total_representation': (total_asset * percent)/100,}
    #    return res

    def on_change_year(self, cr, uid, ids, year, context=None):
        res = {'value': {}}
        if year < int(datetime(datetime.now().year, datetime.now().month, 01).strftime('%Y')):
            warning = {'title': _('Warning!'),
                           'message': _('The year can not be less than the current year.')
                }
            return {'value': {'year': int(datetime(datetime.now().year,datetime.now().month, 01).strftime('%Y'))}, 'warning': warning}
        return res


    def on_change_planning_lines(self, cr, uid, ids, df_asset_planning_line_ids, context=None):
        res = {}
        res['value'] = {}
        month = ''
        if df_asset_planning_line_ids:
            for l in df_asset_planning_line_ids:
                if l[2] != False:
                    if not l[2]['planning_line_area_ids']:
                        #raise osv.except_osv(_('Warning'), _('You can not plan a period more than once.'))
                        warning = {'title': _('Warning!'),
                           'message': _('Must be planned checkup at least one area in the month.')}
                        res['warning']= warning
                    #if l[2]['total_asset_period']< total_representation:
                    #    raise osv.except_osv(_('Warning'), _('The amount of active monthly is less than the total asset to check.'))
                    #else:
                    #    #res['value']['df_asset_planning_line_ids'] = df_asset_planning_line_ids
                    #    res['value']['total_representation'] = total_representation
            #res['value']['df_asset_planning_line_ids']= df_asset_planning_line_ids
        return res

    #def on_change_fiscal_year(self,cr, uid, ids, fiscal_year_id,df_asset_planning_line_ids,check_general ,context=None):
    #    #res = {'value': {}, 'domain': {}}
    #    fiscal_year_obj = self.pool.get('account.fiscalyear')
    #    fiscal_year_id = fiscal_year_obj.browse(cr,uid,fiscal_year_id,context)
    #
    #    res = {'value':{
    #        'check_general':check_general,
    #        'df_asset_planning_line_ids':df_asset_planning_line_ids
    #    }
    #    }
    #    if check_general and df_asset_planning_line_ids:
    #
    #        for lines in df_asset_planning_line_ids:
    #            line_data=lines[2];
    #            perido_id=line_data['period'];
    #            period_obj = self.pool.get('account.period').browse(cr,uid,perido_id)
    #            if period_obj.fiscal_year_id.id != fiscal_year_id.id:
    #                df_asset_planning_line_ids=[]
    #                break
    #        period_general_obj = self.pool.get('account.period').browse(cr,uid,check_general)
    #        if period_general_obj.fiscal_year_id.id !=fiscal_year_id.id:
    #            check_general=[]
    #
    #    # res['value']['responsible'] = area_id.responsible.id
    #    # res['value']['asset_inventory_line_id'] = asset_inventory_lines
    #
    #    res['value'].update(
    #        {
    #            'check_general':check_general,
    #            'df_asset_planning_line_ids':df_asset_planning_line_ids
    #        })
    #
    #
    #    return res

    def create(self, cr, uid, vals, context=None):
        month = []
        areas = {}
        #if key in vals
        # if vals.has_key('df_asset_planning_line_ids') != False and len(vals['df_asset_planning_line_ids']) <= 0:
        #     raise osv.except_osv(_('Warning'),
        #     _('Must be planned at least one month.'))
        if not vals.has_key('df_asset_planning_line_ids') and vals['check_general'] == False:
            raise osv.except_osv(_('Warning'), _('Debe planificar al menos el chequeo general.'))
        if vals.has_key('df_asset_planning_line_ids') != False and len(vals['df_asset_planning_line_ids']) > 0:
            total_asset = 0
            for planning_line in vals['df_asset_planning_line_ids']:
                #if planning_line[2]['total_asset_period'] > vals['total_representation']:
                #   raise osv.except_osv(_('Warning'), _('There are months that exceed the amount of assets to inventory.'))
                if planning_line[2]['total_asset_period'] < vals['total_representation']:
                    raise osv.except_osv(_('Warning'), _('There are months that do not reach the amount of assets inventory.'))

                if planning_line[2]['month'] in month:
                    raise osv.except_osv(_('Warning'), _('You can not plan a month more than once.'))
                else:
                    month.append(planning_line[2]['month'])

                total_asset= total_asset + planning_line[2]['total_asset_period']
            if total_asset < vals['total_asset']:
                raise osv.except_osv(_('Warning'), _('The amount of assets to check must be greater or equal to the total assets.'))
            planning_lines = vals['df_asset_planning_line_ids']
            area_objs = self.pool.get('df.resp.area')
            area_ids = area_objs.search(cr,uid,[])
            list_area = {}
            list_area_planning = {}
            if planning_lines:
                for a in area_objs.browse(cr, uid, area_ids):
                    if a.total_assets != 0:
                        list_area[a.id] = a.total_assets
                for lines in planning_lines:
                    for area in lines[2]['planning_line_area_ids']:
                        if area[2]['area'] not in list_area_planning and area[2]['area'] in list_area:
                            list_area_planning[area[2]['area']]= area[2]['checked_asset_area']
                        elif area[2]['area'] in list_area_planning:
                            list_area_planning[area[2]['area']] = list_area_planning[area[2]['area']] + area[2]['checked_asset_area']
            #area_obj = area_objs.browse(cr,uid,area[2]['area'])
            #if area_obj.total_asset ==0:

                if len(list_area_planning) < len(list_area):
                    raise osv.except_osv(_('Warning'), _('Have not been planned all areas.'))
                else:
                    for area_planning in list_area_planning:
                        if list_area[area_planning] > list_area_planning[area_planning]:
                            area = area_objs.browse(cr,uid,area_planning)
                            raise osv.except_osv(_('Warning'), _("Al area '%s' no se le ha planificado el chequeo de todos los activos")%
                                    (area.name))
        #fiscal_year = self.pool.get('account.fiscalyear').browse(cr,uid,vals['fiscal_year_id'],context=context)
        # if vals['year']==fiscal_year.name:
        #     raise osv.except_osv(_('Warning'), _('The current year is planning should have been done the previous year.'))
        #plan_year =  self.search(cr, uid,[('year', '=',vals['year'])], context=context)
        #if plan_year:
        #    raise osv.except_osv(_('Warning'), _('Already exists planning for the year.'))
        year = int(datetime(datetime.now().year + 1, datetime.now().month, 01).strftime('%Y')),
        plan_now_year = self.search(cr, uid, [('year', '=', year), ('state', '=', 'confirmed')], context=context)
        if plan_now_year:
            raise osv.except_osv(_('Warning'), _('Already confirmed physical inventory planning for next year.'))

        return super(df_asset_planning, self).create(cr, uid, vals, context)

    def confirm(self,cr,uid, ids, context=None):
        planning_obj = self.browse(cr, uid, ids, context=context)
        if not planning_obj[0].df_asset_planning_line_ids and not planning_obj[0].check_general:
            raise osv.except_osv(_('Warning'), _('Debe planificar al menos el chequeo general.'))
        area_confirmed = self.search(cr, uid, [('year', '=', planning_obj[0].year), ('state', '=', 'confirmed')])
        if area_confirmed:
            raise osv.except_osv(_('Warning'), _('Already confirmed physical inventory planning for next year.'))
        self.write(cr, uid, [planning_obj[0].id], {'state': 'confirmed'}, context=context)
        return planning_obj[0].id

    def unlink(self, cr, uid, ids, context=None):
        for planning in self.browse(cr, uid, ids, context=context):
            if planning.state =='confirmed':
                raise osv.except_osv(_('Warning'), _('Can not delete a confirmed planning.'))
        return super(df_asset_planning, self).unlink(cr, uid, ids, context=context)

    def write(self, cr, uid, ids, vals, context=None):
        #vals['total_asset'] = self.total_asset
        planning_id = super(df_asset_planning, self).write(cr, uid, ids, vals, context=context)
        planning_obj = self.browse(cr,uid,ids[0],context=context)
        # if not planning_obj.df_asset_planning_line_ids:
        #     raise osv.except_osv(_('Warning'),
        #                          _('The physical inventory planning must have period.'))
        return planning_id

    def default_get(self, cr, uid, fields, context=None):
        res = super(df_asset_planning, self).default_get(cr, uid,
                                                    fields, context=context)
        employee_id = self.pool.get('hr.employee').search(cr, uid, [('user_id', '=', uid)], context=context)
        res.update({
            'domain_planning': employee_id,
        })
        return res


    _defaults = {
        'total_asset':total_asset,
        'year':int(datetime(datetime.now().year + 1, datetime.now().month, 01).strftime('%Y')),
        'state':'draft',
        'company_id': lambda self, cr, uid, context: self.pool.get('res.company')._company_default_get(cr, uid,
                                                                                                       'account.asset.asset',
                                                                                                       context=context),
    }

df_asset_planning()

class df_asset_planning_line(osv.osv):
    _name = 'df.asset.planning.line'
    _description = "Asset Planning Line"
    _rec_name = 'total_asset_period'


    _columns = {
        'asset_planning_id':fields.many2one('df.asset.planning', 'Asset Planning', ondelete="cascade"),
        'total_asset_period': fields.integer('Total assets'),
        'month': fields.many2one('df.month.planning','Month'),
        'planning_line_area_ids': fields.one2many('df.asset.planning.line.area', 'asset_planning_area_id', 'Areas', required=True),
        'areas': fields.char('Areas', size=255),
    }


    def on_change_total(self, cr, uid, ids, planning_line_area_ids, areas, context=None):
        res = {}
        res['value'] = {}
        list_areas = []
        total = 0
        if planning_line_area_ids:
            for area in planning_line_area_ids:
                if area[2] != False:
                    if area[2]['check_asset_area'] and area[2]['checked_asset_area'] > 0:
                        total +=area[2]['checked_asset_area']
                    else:
                        total +=area[2]['total_asset_area']
                    name_area = self.pool.get('df.resp.area').browse(cr,uid,area[2]['area']).name
                    if name_area not in list_areas:
                        list_areas.append(name_area)
            areas= ', '.join(list_areas)
            res['value']['total_asset_period'] = total
            res['value']['areas'] = areas
        return  res

    #def on_change_met(self,cr, uid, ids, total_asset_period,total_representation, context=None):
    #    res = {}
    #    res['value'] = {}
    #    if total_asset_period:
    #        if total_asset_period > total_representation:
    #            raise osv.except_osv(_('Warning'), _('The amount of assets exceeds the quantity asset to check.'))
    #        # if total_asset_period < total_representation:
    #        #     raise osv.except_osv(_('Error'), _('La cantidad de activos es menor la representación total.'))
    #        else:
    #            res['value']['total_asset_period'] = total_asset_period
    #    return res

    def on_change_period(self, cr, uid, ids, perid, context=None):
        res = {'value':{}}
        asset_obj = self.pool.get('account.asset.asset')
        area_obj = self.pool.get('df.resp.area')
        area_ids = area_obj.search(cr,uid,[])
        for a in area_obj.browse(cr,uid,area_ids,context=None):
            value = a.total_assets
            area_obj.write(cr, uid, [a.id], {'total_assets_area': value}, context=context)
        res['value'] = {'perid': perid, }
        return res

    def create(self, cr, uid, vals, context=None):
        df_asset_planning_line_id = super(df_asset_planning_line, self).create(cr, uid, vals, context)
        return df_asset_planning_line_id

df_asset_planning_line()


class df_asset_planning_line_area(osv.osv):
    _name = 'df.asset.planning.line.area'
    _description = "Asset Planning Line"
    _rec_name = 'total_asset_area'

    def get_areas_ids(self, cr, uid, ids,context=None):
        result = []
        area_obj = self.pool.get('df.resp.area')
        area_ids = area_obj.search(cr,uid,[])

        for a in area_obj.browse(cr,uid,area_ids,context=None):
            if a.total_assets !=0:
                result.append(a.id)
        return result

    _columns = {
        'asset_planning_area_id':fields.many2one('df.asset.planning.line','Asset Planning',ondelete="cascade"),
        'area':fields.many2one('df.resp.area','Areas',domain=[('total_assets_area','!=',0)], required=True),
        'total_asset_area': fields.integer('Total assets'),
        'check_asset_area': fields.boolean('Other quantity'),
        'checked_asset_area': fields.integer('Total assets check',readonly=True),
        'asset_checked_area': fields.integer('Total assets checked',readonly=True),
        }

    def on_change_total_area(self,cr, uid,ids,area,context=None):
        res = {'value':{}}
        asset_obj = self.pool.get('account.asset.asset')
        if area:
            asset_ids = asset_obj.search(cr, uid, [('area', '=', area)])
            total = len(asset_ids)
            res['value'] = {'total_asset_area':total,'checked_asset_area':total,}
        return res

    def on_change_asset_checked(self,cr, uid,ids,total_asset_area,checked_asset_area,context=None):
        res = {'value':{}}
        if checked_asset_area:
            if checked_asset_area <= total_asset_area:
                return {'value': {'asset_checked_area':checked_asset_area}}
            else:
                #raise osv.except_osv(_('Warning'), _('The optional amount can not be greater than the total assets of the area.'))
                warning = {'title': _('Warning!'),
                           'message': _('The optional amount can not be greater than the total assets of the area.')
                }
                return {'value': {'checked_asset_area':False}, 'warning': warning}

        #return res

    _defaults = {
        'check_asset_area': False,
        'checked_asset_area': 0,
        #'area':get_areas_ids
    }

df_asset_planning_line_area()


