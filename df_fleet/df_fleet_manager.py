# -*- encoding: utf-8 -*-
##############################################################################
#
#    Avanzosc - Avanced Open Source Consulting
#    Copyright (C) 2011 - 2012 Avanzosc <http://www.avanzosc.com>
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
#    along with this program.  If not, see http://www.gnu.org/licenses/.
#
##############################################################################

from osv import osv, fields
import pooler
import time
from tools.translate import _


#clases de vehiculos
class fleet_class_vehicle(osv.osv):
    _name = "fleet.class.vehicle"

    _columns = {
                'name':fields.char('Class',size=50,required=True),
                }
    _sql_constraints = [
        ('uniq_name', 'unique (name)', 'The class of the vehicle must be unique !')
    ]

fleet_class_vehicle()
#-------------------------------------------------------------------------


#clase de los vehiculos
class fleet_vehicle(osv.osv):
    _name = "fleet.vehicle"
    _inherits = {"resource.resource": "resource_id"}
    _description = "Holds records of Vehicles"
#    def copy(self, cr, uid, id, default=None,context={}):
#        if not default:
#            default = {}
#        default.update({
#            'name':'New Vehicle Name',
#            'regnno':'New Registration no',
#        })
#        return super(fleet_vehicles, self).copy(cr, uid, id, default, context)
#    
    #def _lastodometer(self,cr,uid,ids,context={}):
   #     return(0.00)
    #def _lastododate(self,cr,uid,ids,context={}):
    #    datetime.datetime.now()
    
    
    _columns = {
                'resource_id':
            fields.many2one('resource.resource', 'Resource',
                                 ondelete='cascade', required=True),
                'regnno':fields.char('Vehicle Registration #',size=11,required=True),
                'year':fields.char('Year',size=4),
                'make':fields.char('Make',size=10),
                'model':fields.char('Model',size=15),
                'serial':fields.char('productSerial #',size=50),
                'type': fields.many2one('fleet.class.vehicle', 'Class', required=True,),
                'status': fields.selection([
                        ('active','Active'),
                        ('inactive','InActive'),
                        ('outofservice','Out of Service'),                        
                        ], 'status', required=True,),
                'ownership': fields.selection([
                        ('owned','Owned'),
                        ('leased','Leased'),
                        ('rented','Rented'),                       
                        ], 'Ownership', required=True),                 
                #'schedname':fields.many2one('fleet.service.templ','PM Schedule',help="Preventive maintainance schedule for this vehicle",required=True),
                'cmil':fields.float('Current Mileage',digits = (16,3)),
                'bmil':fields.float('Base Mileage',digits=(16,3),help="The last recorded mileage"),
                'bdate':fields.date('Recorded Date',help="Date on which the mileage is recorded"),
                'pdate':fields.date('Purchase Date',help="Date of Purchase of vehicle"),
                'pcost':fields.float('Purchase Value',digits=(16,2)),
                'ppartner':fields.many2one('res.partner','Purchased From'),
                'pinvoice':fields.char('Purchase Invoice',size=15),
                'podometer':fields.integer('Odometer at Purchase'),
                'startodometer':fields.integer('Start Odometer',required=True),
                #'lastodometer':fields.function(_lastodometer , method=True ,string='Last Odometer',digits=(11,0)),
                #'lastrecdate':fields.function(_lastododate , method=True , string='on date'),
                'primarymeter':fields.selection([
                                                 ('odometer','Odometer'),
                                                 ('hourmeter','Hour Meter'),
                                                 ],'Primary Meter',required=True),
                'fueltype':fields.selection([
                                             ('hyrbrid','Hybrid'),
                                             ('diesel','Diesel'),
                                             ('gasoline','Gasoline'),
                                             ('cng','C.N.G'),
                                             ('lpg','L.P.G'),
                                             ('electric','Electric')
                                             ],'Fuel Used',required=True),
                #'fuelcardno':fields.one2one('fleet.fuelcards','Fuel Card #'),
                'fueltankcap':fields.float('Fuel Tank Capacity'),
                'warrexp':fields.date('Date',help="Expiry date for warranty of product"),
                'warrexpmil':fields.integer('(or) Mileage',help="Expiry mileage for warranty of product"),
                'location':fields.many2one('stock.location','Stk Location',help="Select the stock location or create one for each vehicle(recommended) so that the spares, tyres etc are assossiated with the vehicle when issued"),
                
                #New 
                'capacity': fields.float('Capacity'),
                'tractive': fields.boolean('Tractive'),
                'authorized_service': fields.char('Authorized service', size=50),
                'parking_place': fields.char('Parking place', size=50),
                'index_consumption': fields.float('Index consumption(Plan)'),
                'number_file': fields.char('FICAV number', size=12),
                'dates_expiration_ficav': fields.date('Dates expiration FICAV'),
                'number_operative_license': fields.char('Number of operative license', size=50),
                'dates_expiration_lot': fields.date('Dates expiration LOT'),
                'route_leaf': fields.boolean('Routing sheet', required=True),
                'resolution': fields.char('Resolution', size=50),
                'available_kilometers': fields.float('Available kilometers'),
                'visibility':fields.boolean('', required=False),
                }
    _defaults={
               'type':lambda *a:'vehicle',
               'status':lambda *a:'active',
               'ownership':lambda *a:'owned',
               'fueltype':lambda *a:'diesel',
               'primarymeter':lambda *a:'odometer',
               'capacity': 0.00,
               'tractive': 1,
               'index_consumption': 0.00,
               'route_leaf': 1,
               'available_kilometers': 0.00,
               'visibility': True,               
               }

        
    _sql_constraints = [
        ('uniq_regn_no', 'unique (regnno)', 'The registration no of the vehicle must be unique !')
    ]
    
fleet_vehicle()
#-------------------------------------------------------------------------

#Destino de los viajes
class df_energy_destiny(osv.osv):
    _name = 'df.energy.destiny'
    _columns = {
            'name': fields.char('Name', size=50, required=True),
    }
    _sql_constraints = [('name_uniq','unique(name)', 'Name of destiny must be unique!')]    
df_energy_destiny()
#---------------------------------------------------------------------------------------------------------

#Hoja de ruta
class df_energy_transport_routing_sheet(osv.osv):
    _name = 'df.energy.transport.routing.sheet'
    
#    def _subquery(self, cr, uid, ids, field_name, arg, context):
#        a = 0
#        veh = self.pool.get('fleet.vehicle')
#        vehicles_ids = veh.search(cr, uid, [('available_kilometers', '>', 0), ('route_leaf', '=', True)], 0, None, None, context, False)
#        
#        routing_ids = self.search(cr, uid, [('return_date', '=', None)], 0, None, None, context, False)
#        routing = self.browse(cr,uid,routing_ids) 
#        for r in routing:
#            if (r.vehicle_id in vehicles_ids) == True:
#                del vehicles_ids[a]
#        a+=1
#       
#        return str(vehicles_ids)

    
    _columns = {
            'name': fields.integer('Number', required=True),
            'vehicle_id': fields.many2one('fleet.vehicle','Vehicle', required=True),
            'available_kilometers': fields.float('Available kilometers', readonly=True),
            'delivery_date': fields.date('Delivery Date', required=True),
            'received_id': fields.many2one('hr.employee', 'Received by',required=True),
            'enebled_id': fields.many2one('hr.employee', 'Enabled by'),
            'total_kilometers': fields.float('Total kilometers', required=True),
            'total_hours': fields.float('Total hours'),
            'total_travel': fields.integer('Total travel'),
            'return_date': fields.date('Return Date'),
            'canceled': fields.boolean('Canceled'),
            'active': fields.boolean('Active'),
            'observations': fields.text('Observations'),
            'drivers_id': fields.one2many('df.energy.transport.drivers', 'routing_sheet_id', 'Drivers'),
            'details_id': fields.one2many('df.energy.transport.details.routing.sheet', 'routing_sheet_id', 'Details'),
            #'subquery': fields.function(_subquery,method=True, type='char'),
            'visibility':fields.boolean('', required=False),
            'state': fields.selection([
                    ('new','New'), 
                    ('close','Close')], 'State', readonly=True, select=True),
    }
    
    _defaults = {
             'delivery_date': lambda *a:time.strftime('%Y-%m-%d %H:%M:00'),
             'active': 1,
             'available_kilometers': 0.00,
             'total_kilometers': 0.00,
             'total_hours': 0.00,
             #'subquery': lambda self, cr, uid, context: self._subquery(cr, uid, None, None, None, context),
             'visibility': True,
             'state': 'new',
    }
    
    
    _sql_constraints = [('uniq','unique(name, vehicle_id, delivery_date)', 'Number, vehicle and delivery date must be unique!')]        
    
    def onchange_vehicle(self, cr, uid, ids, vehicle_id, context=None):     
        if vehicle_id:
            vehicle=self.pool.get('fleet.vehicle').browse(cr,uid,vehicle_id)                        
            return {'value': {'available_kilometers':vehicle.available_kilometers}}    
            
    def check_dates(self, cr, uid, ids, context=None):
        deliver = self.read(cr, uid, ids[0], ['delivery_date', 'return_date'])
        if deliver['delivery_date'] and deliver['return_date']:
            if deliver['delivery_date'] > deliver['return_date']:
                return False
        return True 
    
    def check_km(self, cr, uid, ids, context=None):
        deliver = self.read(cr, uid, ids[0], ['return_date', 'total_kilometers'])
        if (deliver['return_date'] and  deliver['total_kilometers'] == 0) or (not deliver['return_date'] and  deliver['total_kilometers'] != 0):
                return False
        return True 
    
    _constraints = [
        (check_dates, 'Error!  Deliver date must be lower then return date.', ['delivery_date', 'return_date']),
        (check_km, 'Must enter the total kilometers and return date.', ['return_date', 'total_kilometers'])
        ]
    
    def routing_sheet_new(self, cr, uid, ids, context=None):
        return True
    
    def routing_sheet_close(self, cr, uid, ids, context=None):
        user = self.pool.get('res.users').browse(cr, uid, uid)
        if not context:
            context = {}
        context.update({'lang':user.context_lang})
        for id in ids:
            routing_sheet = self.browse(cr,uid,id)
            
            if routing_sheet.return_date and routing_sheet.total_kilometers!=0:
                self.write(cr, uid, ids, {'state':'close'})
            else:
                raise osv.except_osv(_("Error !"), _("Must enter the total kilometers and return date"))
                   
        return True
    
    def create(self, cr, uid, vals, context=None):

        """
        
        """
        res = {}
        vehicle=self.pool.get('fleet.vehicle').browse(cr,uid,vals['vehicle_id'])
        
        
        if self.search(cr,uid,[('vehicle_id', '=', vals['vehicle_id']),('state','=', 'new')], count=True) != 0:
            raise osv.except_osv(_("Error !"), _("Vehicle with routing sheet pending"))
            return res
         
        elif vehicle.available_kilometers <= 0:
            raise osv.except_osv(_("Error !"), _("No available kilometers"))
            return res
        
        elif (vehicle.available_kilometers) < float(vals['total_kilometers']): 
            raise osv.except_osv(_("Error !"), _("Total kilometers greater than the available")) 
        elif (vals['delivery_date'] < vehicle.pdate): 
            raise osv.except_osv(_("Error !"), _("Incorrect date"))
        else:
            self.pool.get('fleet.vehicle').write(cr, uid, vals['vehicle_id'],{'available_kilometers': vehicle.available_kilometers - float(vals['total_kilometers']), 'visibility': False})
            res = super(df_energy_transport_routing_sheet, self).create(cr, uid, vals, context)
    
        
        routing_sheet_id = self.search(cr, uid, [('vehicle_id', '=', vehicle.id)])
        if len(routing_sheet_id) > 1:
            self.write(cr, uid, routing_sheet_id[-2],{'visibility': False})
        return res
    
    def write(self, cr, uid, ids, vals, context=None):
        """
       
        """
        res = {}  
        obj = self.browse(cr, uid, ids)     
        if vals.has_key('vehicle_id'):
            object = self.browse(cr, uid, ids[0], context=context)
            old_vehicle = self.pool.get('fleet.vehicle').browse(cr, uid, object.vehicle_id.id, context=context)
            new_vehicle = self.pool.get('fleet.vehicle').browse(cr, uid, vals['vehicle_id'], context=context)
            self.pool.get('fleet.vehicle').write(cr, uid, object.vehicle_id.id, { 'available_kilometers': old_vehicle.available_kilometers + object.total_kilometers})
            self.pool.get('fleet.vehicle').write(cr, uid, vals['vehicle_id'], {'available_kilometers': new_vehicle.available_kilometers - object.total_kilometers})
                      
            
        if vals.has_key('return_date'):
            object = self.browse(cr, uid, ids[0], context=context)
            if vals['return_date'] >= object.delivery_date:
                vals.update({'return_date': vals['return_date']})
            else:
                raise osv.except_osv(_("Error !"), _("Return date not valid"))
        
        if vals.has_key('total_kilometers'):
            object = self.browse(cr, uid, ids[0], context=context)
            old_vehicle = self.pool.get('fleet.vehicle').browse(cr, uid, object.vehicle_id.id, context=context)
            value = object.total_kilometers - vals['total_kilometers']
            
        if vals.has_key('delivery_date'):
            if obj[0].vehicle_id.pdate != False:
                if (vals['delivery_date'] < obj[0].vehicle_id.pdate): 
                    raise osv.except_osv(_("Error !"), _("Incorrect date"))
            
                        
            self.pool.get('fleet.vehicle').write(cr, uid, object.vehicle_id.id, { 'available_kilometers': old_vehicle.available_kilometers + value})
                
            
        res = super(df_energy_transport_routing_sheet, self).write(cr, uid, ids, vals, context=context)
        return res
    
    def unlink(self, cr, uid, ids, context=None):
       
        res = {}
        for id in ids:

            object = self.browse(cr, uid, id, context = context)
            if object.visibility == True:
                vehicle = self.pool.get('fleet.vehicle').browse(cr, uid, object.vehicle_id.id, context=context)
                self.pool.get('fleet.vehicle').write(cr, uid, object.vehicle_id.id, { 'available_kilometers': vehicle.available_kilometers + object.total_kilometers})
                res = super(df_energy_transport_routing_sheet, self).unlink(cr, uid, id)
                
                routing_sheet = self.search(cr,uid,[('vehicle_id', '=', vehicle.id)])
                if len(routing_sheet) != 0:
                    self.write(cr, uid, routing_sheet[-1], { 'visibility': True})
                
            else:
                raise osv.except_osv(_("Error !"), _("You can only delete the last routing sheet"))
                   
        return res
    
df_energy_transport_routing_sheet() 
#------------------------------------------------------------------------------------------------

#Driver
class df_energy_transport_drivers(osv.osv):
    _name = 'df.energy.transport.drivers'            
    _columns = {      
            'routing_sheet_id': fields.many2one('df.energy.transport.routing.sheet', 'Routing Sheet', required=True, ondelete='cascade', readonly = True),  
            'worker_id': fields.many2one('hr.employee', 'Worker', required=True),
    }
    
    
    
    

    _rec_name = 'worker_id'
    _sql_constraints = [('uniq','unique(routing_sheet_id, worker_id)', 'Routing sheet and worker must be unique!')] 
    
df_energy_transport_drivers()    
#-------------------------------------------------------------------------------------------------------------

#Detalles de la hoja de ruta
class df_energy_transport_details_routing_sheet(osv.osv):
    _name = 'df.energy.transport.details.routing.sheet'
    _columns = {
            'routing_sheet_id': fields.many2one('df.energy.transport.routing.sheet', 'Routing Sheet', required=True, ondelete='cascade', readonly = True),
            'name': fields.integer('Order number'),
            'origin_id': fields.many2one('df.energy.destiny', 'Origin'),
            'destiny_id': fields.many2one('df.energy.destiny', 'Destiny'),
            'output_date': fields.date('Output date'),
            'arrival_date': fields.date('Arrival date'),
            'output_kilometers': fields.float('Output kilometers'),
            'arrival_kilometers': fields.float('Arrival kilometers'),
            'leads': fields.char('Leads', size=30),     
    }
    _sql_constraints = [('uniq','unique(routing_sheet_id, name)', 'Routing sheet and order number must be unique!')]
    
    def check_dates(self, cr, uid, ids, context=None):
        deliver = self.read(cr, uid, ids[0], ['output_date', 'arrival_date'])
        if deliver['output_date'] and deliver['arrival_date']:
            if deliver['output_date'] > deliver['arrival_date']:
                return False
        return True 
    
    def check_destiny(self, cr, uid, ids, context=None):
        deliver = self.read(cr, uid, ids[0], ['origin_id', 'destiny_id'])
        if deliver['origin_id'] and deliver['destiny_id']:
            if deliver['origin_id'] == deliver['destiny_id']:
                return False
        return True 
    
    _constraints = [
        (check_dates, 'Error!  Output date must be lower then arrival date.', ['output_date', 'arrival_date']),
        (check_destiny, 'Error!  Destinations can not be equal.', ['origin_id', 'destiny_id']),
        ]   
df_energy_transport_details_routing_sheet() 
#------------------------------------------------------------------------------------------------

#Hoja de ruta para otros vehiculos
class df_energy_transport_routing_sheet_other(osv.osv):
    _name = 'df.energy.transport.routing.sheet.other'
    _columns = {
            
            'vehicle_id': fields.many2one('fleet.vehicle','Vehicle', required=True),
            'available_kilometers': fields.float('Available kilometers', readonly=True),
            'delivery_date': fields.date('Date', required=True),
            'total_kilometers': fields.float('Total kilometers', required=True),
            'observations': fields.text('Observations'),            
            'visibility':fields.boolean('', required=False),
    }
    
    _defaults = {
             'delivery_date': lambda *a:time.strftime('%Y-%m-%d %H:%M:00'),
             'available_kilometers': 0.00,
             'total_kilometers': 0.00,
             'visibility': True,
    }
    
    
    _sql_constraints = [('uniq','unique(vehicle_id, delivery_date)', 'Number and delivery date must be unique!')]
    
    def onchange_vehicle(self, cr, uid, ids, vehicle_id):     
        if vehicle_id:
            vehicle=self.pool.get('fleet.vehicle').browse(cr,uid,vehicle_id) 
            return {'value': {'available_kilometers':vehicle.available_kilometers}}

    
    def create(self, cr, uid, vals, context=None):

        """
        
        """
        res = {}
        vehicle=self.pool.get('fleet.vehicle').browse(cr,uid,vals['vehicle_id'])
        
        if vehicle.available_kilometers <= 0:
            raise osv.except_osv(_("Error !"), _("No available kilometers"))
            return res
        elif (vehicle.available_kilometers) < float(vals['total_kilometers']): 
            raise osv.except_osv(_("Error !"), _("Total kilometers greater than the available"))
        elif (vals['delivery_date'] < vehicle.pdate): 
            raise osv.except_osv(_("Error !"), _("Incorrect date"))
        
        
        self.pool.get('fleet.vehicle').write(cr, uid, vals['vehicle_id'],{'available_kilometers': vehicle.available_kilometers - float(vals['total_kilometers'])})
        res = super(df_energy_transport_routing_sheet_other, self).create(cr, uid, vals, context)
        routing_sheet_other_id = self.search(cr, uid, [('vehicle_id', '=', vehicle.id)])
        if len(routing_sheet_other_id) > 1:
            self.write(cr, uid, routing_sheet_other_id[-2],{'visibility': False})
        return res
    
    def write(self, cr, uid, ids, vals, context=None):
        """
       
        """
        res = {}
        obj = self.browse(cr, uid, ids)  
        if vals.has_key('vehicle_id'):
            object = self.browse(cr, uid, ids[0], context=context)
            old_vehicle = self.pool.get('fleet.vehicle').browse(cr, uid, object.vehicle_id.id, context=context)
            new_vehicle = self.pool.get('fleet.vehicle').browse(cr, uid, vals['vehicle_id'], context=context)
            self.pool.get('fleet.vehicle').write(cr, uid, object.vehicle_id.id, { 'available_kilometers': old_vehicle.available_kilometers + object.total_kilometers})
            self.pool.get('fleet.vehicle').write(cr, uid, vals['vehicle_id'], {'available_kilometers': new_vehicle.available_kilometers - object.total_kilometers})
                      
        
        if vals.has_key('total_kilometers'):
            object = self.browse(cr, uid, ids[0], context=context)
            old_vehicle = self.pool.get('fleet.vehicle').browse(cr, uid, object.vehicle_id.id, context=context)
            value = object.total_kilometers - vals['total_kilometers']
            self.pool.get('fleet.vehicle').write(cr, uid, object.vehicle_id.id, { 'available_kilometers': old_vehicle.available_kilometers + value})
                
        if vals.has_key('delivery_date'):
            if obj[0].vehicle_id.pdate != False:
                if (vals['delivery_date'] < obj[0].vehicle_id.pdate): 
                    raise osv.except_osv(_("Error !"), _("Incorrect date"))   
             
        res = super(df_energy_transport_routing_sheet_other, self).write(cr, uid, ids, vals, context=context)
        return res
    
    def unlink(self, cr, uid, ids, context=None):
       
        res = {}
        for id in ids:

            object = self.browse(cr, uid, id, context = context)
            if object.visibility == True:
                vehicle = self.pool.get('fleet.vehicle').browse(cr, uid, object.vehicle_id.id, context=context)
                self.pool.get('fleet.vehicle').write(cr, uid, object.vehicle_id.id, { 'available_kilometers': vehicle.available_kilometers + object.total_kilometers})                
                res = super(df_energy_transport_routing_sheet_other, self).unlink(cr, uid, id)
                
                routing_sheet = self.search(cr,uid,[('vehicle_id', '=', vehicle.id)])
                if len(routing_sheet) != 0:
                    self.write(cr, uid, routing_sheet[-1], { 'visibility': True})
            else:
                raise osv.except_osv(_("Error !"), _("Invalid operation"))
                   
        return res
df_energy_transport_routing_sheet_other()
#------------------------------------------------------------------------------------------------------

#Plan de consumo por vehiculo
class df_energy_transport_vehicle_consumption_plan(osv.osv):
    _name = 'df.energy.transport.vehicle.consumption.plan'
    _columns = {
            
            'vehicle_id': fields.many2one('fleet.vehicle','Vehicle', required=True),
            'year': fields.char('Year', size=4, required=True ),
            'month': fields.selection([(1, 'January'), (2, 'February'), (3, 'March'), (4, 'April'), (5, 'May'), (6, 'June'), (7, 'July'), (8, 'August'), (9, 'September'), (10, 'October'), (11, 'November'), (12, 'December')], 'Month', required=True),                        
            'plan': fields.float('Plan', required=True),
            'visibility':fields.boolean('', required=False),
    }
    
    
    
    def check_value(self, cr, uid, ids, context=None):
        value = self.read(cr, uid, ids[0], ['plan'])
        if value['plan'] <= 0:             
            return False
        return True

    _constraints = [
        (check_value, 'The plan should be bigger than zero.', ['plan'])
    ]
    
    _defaults = {
             'year':  time.strftime('%Y', time.localtime()),
             'month': int(time.strftime('%m', time.localtime())),
             'plan': 0.00,             
             'visibility': True,
    }
    
    _sql_constraints = [('uniq','unique(vehicle_id, year, month)', 'Vehicle, month and age must be unique!')]
    

    def create(self, cr, uid, vals, context=None):

        """
        
        """
        res = {}
        res = super(df_energy_transport_vehicle_consumption_plan, self).create(cr, uid, vals, context)
        return res
    
    def write(self, cr, uid, ids, vals, context=None):
        """
       
        """
        res = {}
        
        res = super(df_energy_transport_vehicle_consumption_plan, self).write(cr, uid, ids, vals, context=context)
        return res

#===============================================================================
#    def create(self, cr, uid, vals, context=None):
# 
#        """
#        
#        """
#        res = {}
#        vals.update({'month': vals['date'][5:7], 'age': vals['date'][0:4]})
#        
#        res = super(df_energy_transport_vehicle_consumption_plan, self).create(cr, uid, vals, context)
#        return res
#    
#    def write(self, cr, uid, ids, vals, context=None):
#        """
#       
#        """
#        res = {}
#        if vals.has_key('date'):            
#            self.write(cr, uid, ids[0], { 'month': vals['date'][5:7]})            
#        
#        res = super(df_energy_transport_vehicle_consumption_plan, self).write(cr, uid, ids, vals, context=context)
#        return res
#===============================================================================

    
df_energy_transport_vehicle_consumption_plan()
#------------------------------------------------------------------------------------------------------

#Litros en el tanque por vehículo en el mes
class df_energy_transport_vehicle_liter_tank(osv.osv):
    _name = 'df.energy.transport.vehicle.liter.tank'
    _columns = {
            
            'vehicle_id': fields.many2one('fleet.vehicle','Vehicle', required=True),            
            'year': fields.char('Year', size=4,required=True ),
            'month': fields.selection([(1, 'January'), (2, 'February'), (3, 'March'), (4, 'April'), (5, 'May'), (6, 'June'), (7, 'July'), (8, 'August'), (9, 'September'), (10, 'October'), (11, 'November'), (12, 'December')], 'Month', required=True), 
            'liters': fields.float('Liters', required=True),
            'visibility':fields.boolean('', required=False),
    }
    
    _defaults = {
             'liters': 0.00,             
             'visibility': True,
    }
    
    def check_value(self, cr, uid, ids, context=None):
        value = self.read(cr, uid, ids[0], ['liters'])
        if value['liters'] <= 0:             
            return False
        return True

    _constraints = [
        (check_value, 'The liters should be bigger than zero.', ['liters'])
    ]
    
    _sql_constraints = [('uniq','unique(vehicle_id, month, year)', 'Vehicle, month and year must be unique!')]
    
#===============================================================================
#    def create(self, cr, uid, vals, context=None):
# 
#        """
#        
#        """
#        res = {}
#        vals.update({'month': vals['date'][5:7], 'age': vals['date'][0:4]})
#        
#        res = super(df_energy_transport_vehicle_liter_tank, self).create(cr, uid, vals, context)
#        return res
#    
#    def write(self, cr, uid, ids, vals, context=None):
#        """
#       
#        """
#        res = {}
#        if vals.has_key('date'):            
#            self.write(cr, uid, ids[0], { 'month': vals['date'][5:7]})            
#        
#        res = super(df_energy_transport_vehicle_liter_tank, self).write(cr, uid, ids, vals, context=context)
#        return res
#===============================================================================
    
df_energy_transport_vehicle_liter_tank()
#------------------------------------------------------------------------------------------------------
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
