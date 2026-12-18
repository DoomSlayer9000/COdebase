# -*- coding: utf-8 -*-

from datetime import date, time, datetime, timedelta
from osv import osv, fields
import re
import crm
import time
from tools.translate import _
from mail.mail_message import to_email
from openerp.addons.crm.crm import crm_case


class res_partner_address(osv.osv):
    _inherit = "res.partner.address"
    

#    def create(self, cr, user, vals, context=None):
#        return super(res_partner_address, self).create(
#                    cr, user,
#                    self._name2first_last_name(vals, context=context),
#                    context=context)
#
#    def write(self, cr, user, ids, vals, context=None):
#        return super(res_partner_address, self).write(
#                    cr, user, ids,
#                    self._name2first_last_name(vals, context=context),
#                    context=context)
#
#    def _name2first_last_name(self, vals, context=None):
#        if (vals and 'name' in vals
#                and isinstance(vals['name'], (unicode, str)) 
#                and ('first_name' not in vals or 'last_name' not in vals)):
#            contact = vals['name'].rsplit(' ', 1)
#            vals['first_name' if 'first_name' not in vals 
#                    else 'last_name'] = contact[0]
#            vals['last_name' if 'last_name' not in vals 
#                    else 'last_name'] = contact[1] if len(contact) > 1 else ''
#        return vals
    
    def unlink(self, cursor, user, ids, context=None):

        crm_id = self.pool.get('crm.lead').search(cursor, user, [('partner_address_id', 'in', ids) ])

        if crm_id:
            raise osv.except_osv(_('Invalid action !'), _('You cannot delete a contact which is assigned to lead and opportunity.'))

        return super(res_partner_address,self).unlink(cursor, user, ids, context=context)

res_partner_address()

   
class res_partner(osv.osv):

    _inherit = 'res.partner'

    def unlink(self, cursor, user, ids, context=None):

        
        partner_id = self.pool.get('crm.lead').search(cursor, user, [('partner_id', 'in', ids)])

        
        if partner_id:
            raise osv.except_osv(_('Invalid action !'), _('You cannot delete a partner which is assigned to lead and opportunity'))

        return super(res_partner,self).unlink(cursor, user, ids, context=context)
    
res_partner()





