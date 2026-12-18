#-*- coding: utf-8 -*-
'''
@author: Desoft Hlg
'''
from osv import fields, osv
import time
import datetime

class df_hr_driving_license(osv.osv):
    """ Class that manages driving licenses of employees """
    _name = "df.hr.driving.license"
    _description = "Driving License"
    _rec_name = "license_number"

    _columns = {
         'license_number': fields.char('License Number',size=16),
         'expedite_date': fields.date('Expedite Date'),
         'expire_date': fields.date('Expire Date'),
         }

    _sql_constraints = [
        ('number_unique', 'unique(license_number)', 'The license number must be unique!'),
    ]

df_hr_driving_license()

class df_hr_driving_license_type(osv.osv):
    """ Class that manages driving licenses types """
    _name = "df.hr.driving.license.type"
    _description = "Driving License Type Date"
    _rec_name = "type_id"
    _columns = {
         'type_id': fields.many2one('df.hr.classifier.driving.license.type', 'Type',required=True),
         'expedite_date': fields.date('Expedite Date', required=True),
         'employee_id': fields.many2one('hr.employee', 'Employee', ondelete="cascade")
    }

    _defaults = {
                 'expedite_date': lambda *a: time.strftime("%Y-%m-%d"),
                }

df_hr_driving_license_type()


class hr_employee(osv.osv):
     """ Inherits from original class of employees for including fields relate to the driving license"""
     _inherit = "hr.employee"

     def create(self, cr, uid, vals, context=None):
        """ Creates the driving license record and assing license_id field to the employee """
        if context == None:
            context = {}
        obj_license = self.pool.get('df.hr.driving.license')
        license_number = vals['license_number'] if 'license_number' in vals else None
        expedite_date = vals['expedite_date'] if 'expedite_date' in vals else False
        expire_date = vals['expire_date'] if 'expire_date' in vals else False

        vals['license_id'] = obj_license.create(cr, uid, {'license_number':license_number,
                                                          'expedite_date':expedite_date,
                                                          'expire_date':expire_date,
                                                          }, context=context)
        return super(hr_employee, self).create(cr, uid, vals, context=context)

     def write(self, cr, uid, ids, vals, context=None):
        """ Creates the driving license record if necessary and assing license_id field to the employee """
        for id in ids:
            employee = self.browse(cr, uid, id)
            if not employee.license_id:
                obj_license = self.pool.get('df.hr.driving.license')
                license = obj_license.create(cr, uid, {}, context=context)
                res = {}
                for key in vals.keys():
                    if key in 'license_number,expedite_date,expire_date' :
                        res[key] = vals[key]
                if res:
                    obj_license.write(cr, uid, [license], res, context=context)
                vals['license_id'] = license
            return super(hr_employee, self).write(cr, uid, ids, vals, context=context)
        return True

     def _check_dates(self, cr, uid, ids, context=None):
        """ Checks that expedite date of license type must be less than the expire date of the license """
        obj = self.browse(cr, uid, ids[0])
        if obj.license_id and obj.type_ids:
            license=self.pool.get('df.hr.driving.license').browse(cr,uid,obj.license_id.id)
            for type in obj.type_ids:
                lt=self.pool.get('df.hr.driving.license.type').browse(cr, uid, type.id)
                if lt.expedite_date and lt.expedite_date >= license.expire_date:
                    return False
        return True

     def _check_types(self, cr, uid, ids, context=None):
        """ Checks that type and expedite date of license types must be unique """
        obj = self.browse(cr, uid, ids[0])
        if obj.type_ids:
            for type in obj.type_ids:
                lt=self.pool.get('df.hr.driving.license.type').browse(cr, uid, type.id)
                for type in obj.type_ids:
                    temp=self.pool.get('df.hr.driving.license.type').browse(cr, uid, type.id)
                    if lt.id!=temp.id and lt.type_id==temp.type_id and lt.expedite_date==temp.expedite_date:
                        return False
        return True


     _columns = {
         'license_id': fields.many2one('df.hr.driving.license', 'Driving License'),
         'license_number': fields.related('license_id', 'license_number', type='char', string="License number", store=True),
         'expedite_date': fields.related('license_id', 'expedite_date', type='date', string="Expedite Date", store=True),
         'expire_date': fields.related('license_id', 'expire_date', type='date', string="Expire Date", store=True),
         'type_ids': fields.one2many('df.hr.driving.license.type','employee_id', string="Types"),
     }


     _constraints = [
        (_check_dates, "The expedite date of license type must be less than the expire date of the license", []),
        (_check_types, "The type and expedite date of license types must be unique", []),
                    ]
     def onchange_expedite_date(self, cr, uid, ids, expedite_date, context=None):
         """ Updates expire date when user changes the license expedite date
         :param expedite_date: License expedite date
         :return: dict of values
         """
         expedite_date = datetime.datetime.strptime(expedite_date,"%Y-%m-%d")
         date_expire = datetime.date(expedite_date.year + 10,expedite_date.month,expedite_date.day)
         return {'value':{'expire_date': str(date_expire)}}

hr_employee()

