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

from osv import osv
from osv import fields
import sys
import re
import smtplib
import openerp.tools as tools
from tools.translate import _
from smtplib import *



class df_notify_config(osv.osv):
     _name = "df.notify.config"
     _description = "Mail Server Settings."
     _inherit = "ir.mail_server"

     _columns = {
        'smtp_user': fields.char('Username', size=64),
        'smtp_pass': fields.char('Password', size=64),
    }

     def _validate_fields(self, cr, uid, values, context):
         if values.has_key('name'):
             regex = re.match("^([\w])+([\s]|[\w])*$", values['name'])
             if not regex:
                 raise osv.except_osv(_('Error'), _("The description just accept letters and numbers!"))

         if values.has_key('sequence'):
             regex = re.match("^[\d]+$", str(values['sequence']))
             if (not regex) or (values['sequence'] == 0):
                 raise osv.except_osv(_('Error'), _("The priority just accept a number other than 0 and without decimal part!"))

         if values.has_key('smtp_host'):
             mask = values['smtp_host'].split('.')
             regex = re.match("^[\w.]+$", values['smtp_host'])
             if ('' in mask) or (not regex):
                 raise osv.except_osv(_('Error'), _("The SMTP server just accept letters, numbers and points as part of name! \n Can't begin or end never with point."))

         if values.has_key('smtp_port'):
             regex = re.match("^[\d]+$", str(values['smtp_port']))
             if (not regex) or (values['smtp_port'] == 0):
                 raise osv.except_osv(_('Error'), _("The SMTP port just accept a number without decimal part!"))

         if values.has_key('smtp_user'):
             regex = re.match("^[a-zA-Z0-9\\-\\.\\_]+\\@(\\[?)[a-zA-Z0-9\\-\\.]+\\.([a-zA-Z]{2,3}|[0-9]{1,3\})(\\]?)$", values['smtp_user'])
             if not regex:
                 raise osv.except_osv(_('Error'), _("Please supply a valid email address!"))
         return True




     def create(self, cr, uid, values, context=None):
         if self._validate_fields(cr, uid, values, context):
             return super(df_notify_config, self).create(cr, uid, values, context=context)

     def write(self, cr, uid, ids, values, context=None):
         if self._validate_fields(cr, uid, values, context):
             return super(df_notify_config, self).write(cr, uid, ids, values, context=None)
         
     def test_smtp_connection(self, cr, uid, ids, context=None):
        for smtp_server in self.browse(cr, uid, ids, context=context):
            smtp = False
            try:
                smtp = self.connect(smtp_server.smtp_host, smtp_server.smtp_port, user=smtp_server.smtp_user,
                                    password=smtp_server.smtp_pass, encryption=smtp_server.smtp_encryption,
                                    smtp_debug=smtp_server.smtp_debug)
            except Exception, e:
                if isinstance(e, SMTPAuthenticationError):
                    raise osv.except_osv(_("Connection test failed!"), _("Here is what we got instead:\n Authentication failed"))
                    
                raise osv.except_osv(_("Connection test failed!"), _("Here is what we got instead:\n %s") % tools.ustr(e))
            finally:
                try:
                    if smtp: smtp.quit()
                except Exception:
                    # ignored, just a consequence of the previous exception
                    pass
        raise osv.except_osv(_("Connection test succeeded!"), _("Everything seems properly set up!"))
     
     def connect(self, host, port, user=None, password=None, encryption=False, smtp_debug=False):

        if encryption == 'ssl':
            
            if not 'SMTP_SSL' in smtplib.__all__:
                smtplib.__all__.append('SMTP_SSL')
                        
            if not 'SMTP_SSL' in smtplib.__all__:
                
                raise osv.except_osv(
                             _("SMTP-over-SSL mode unavailable"),
                             _("Your OpenERP Server does not support SMTP-over-SSL. You could use STARTTLS instead."
                               "If SSL is needed, an upgrade to Python 2.6 on the server-side should do the trick."))
            connection = smtplib.SMTP_SSL(host, port)
        else:
            connection = smtplib.SMTP(host, port)
        connection.set_debuglevel(smtp_debug)
        if encryption == 'starttls':

            connection.starttls()

        if user:

            user = tools.ustr(user).encode('utf-8')
            password = tools.ustr(password).encode('utf-8') 
            connection.login(user, password)
        return connection


df_notify_config()
