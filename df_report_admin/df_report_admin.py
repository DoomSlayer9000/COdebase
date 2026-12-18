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

from compiler.pycodegen import EXCEPT
from email.Encoders import encode_base64
from email.MIMEBase import MIMEBase
from email.MIMEImage import MIMEImage
from email.MIMEMultipart import MIMEMultipart
from email.mime.audio import MIMEAudio
from email.mime.text import MIMEText
from email.utils import COMMASPACE
from osv import fields, osv
from report import *
from tools.translate import _
from types import TypeType
from uu import decode
import BaseHTTPServer
import addons
import base64
import io
import mimetools
import mimetypes
import os
import random
import re
import smtplib
import socket
import sys
import tempfile
import time
import xmlrpclib
from string import uppercase, upper


class df_report_admin(osv.osv):

    _name = "df.report.admin"
    _description = "Management of Reports"
    _inherit = 'ir.actions.report.xml'

    _columns = {
                'output_format': fields.selection([('pdf', 'PDF'), ('html', 'HTML'), ('txt', 'TXT')]),
                'model_id': fields.many2one('ir.model', 'Object', ondelete='cascade', select=True),
                'server_folder':fields.boolean('To server folder'),
                'file':fields.binary('Report template', required=True),
                'filename':fields.char('File name', size=256),
               }

    _defaults = {
        'server_folder' : True,
        'output_format' : 'pdf',
    }


    def format(self, var):
        if isinstance(var, unicode):
           return var.encode('latin-1')
        return var

    def _validate_fields(self, cr, uid, values, context):
        if values.has_key('name'):
            regex = re.match("^([\w])+([\s]|[\w])*$", values['name'])
            if not regex:
                raise osv.except_osv(_('Error'), _("The name just accept letters and numbers! \n Besides no must begin with space."))
        return True
    
    def _check_perms_uid(self, cr, uid, context):
        if not (uid == 1):
            user_logged = self.pool.get('res.users')
            ids = user_logged.search(cr, uid, [('id', '=', uid)], context=context)
            result = user_logged.browse(cr, uid, ids[0])
            have_perm = [True for obj in result.groups_id if obj.name == 'Report Manager']
            if have_perm:
                return 1
            else:
                return uid
        else:
            return uid           
             
    
    def QuotedStr(self, cad):
       return str(cad).replace("'", '"')
    

    def create(self, cr, uid, values, context=None):
        if not values['filename']:
                raise osv.except_osv(_('Error'), _("You must select one template file!"))

        self._validate_fields(cr, uid, values, context)
        chopped_name = values['filename'].split('.')
        if chopped_name[len(chopped_name) - 1].upper() != 'RML':
            raise osv.except_osv(_('Error'), _("The extension of the file is not RML! \n Please try to select another template file."))

        result_name = "rnd"
        for i in range(5):
            result_name = result_name + random.choice('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ1234567890')

        report_name = values['name'] + "." + result_name

        model_related = self.pool.get('ir.model').browse(cr, uid, values['model_id'], context=context)

        if values.has_key('file'):
            data = content = base64.decodestring(values['file'])
            download_data = content = str(values['file'])

        values2 = {}
        values['report_name'] = report_name
        values['model'] = model_related.model
        values['report_type'] = values['output_format']
        values['report_rml_content_data'] = self.QuotedStr(data)  
        values['file'] = download_data
        values['type'] = "ir.actions.report.xml"

        result = super(df_report_admin, self).create(cr, uid, values, context.update({'only_create':True}))

        self.register_all(cr)

        obj = self.browse(cr, uid, result, context=context)

        data = {'name': obj.name,
                    'key': 'action',
                    'model': obj.model,
                    'value': 'ir.actions.report.xml,%s' % result,
                    'key2': "client_print_multi"}

        button = self.pool.get('ir.values')
        button.create(cr, self._check_perms_uid(cr, uid, context), data, context=context)

        return result


    def write(self, cr, uid, ids, values, context=None):
        if not context.get('only_create', False):
            self._validate_fields(cr, uid, values, context)
            if values.has_key('file'):
                chopped_name = values['filename'].split('.')
                if  chopped_name[len(chopped_name) - 1] != 'rml':
                    raise osv.except_osv(_('Error'), _("The extension of the file is not RML! \n Please try to select another template file."))

                data = content = base64.decodestring(values['file'])
                download_data = content = str(values['file'])

                values['report_rml_content_data'] = data
                values['file'] = download_data

            if values.has_key('model_id'):
                model_related = self.pool.get('ir.model').browse(cr, uid, values['model_id'], context=context)
                values['model'] = model_related.model

            if values.has_key('output_format'):
                values['report_type'] = values['output_format']

            button = self.pool.get('ir.values')
            pattern = 'ir.actions.report.xml,' + str(ids if isinstance(ids, long) else ids[0])

            print_buttons = button.search(cr, self._check_perms_uid(cr, uid, context), [('value', '=', pattern)], context=context)
            button.unlink(cr, self._check_perms_uid(cr, uid, context), print_buttons, context=context)

            result = super(df_report_admin, self).write(cr, uid, ids, values, context=context)
            obj = self.browse(cr, uid, ids if isinstance(ids, long) else ids[0], context=context)
            data = {
                    'name': obj.name,
                    'key': 'action',
                    'model': obj.model,
                    'value': 'ir.actions.report.xml,%s' % (obj.id),
                    'key2': "client_print_multi"
                    }
            
            button.create(cr, self._check_perms_uid(cr, uid, context), data, context=context)
            
            return result
        else:
            return super(df_report_admin, self).write(cr, uid, ids, values, context=context)
                                


    def unlink(self, cr, uid, ids, context=None):
        button = self.pool.get('ir.values')
        button_pattern = 'ir.actions.report.xml,' + str(ids[0])
        cr.execute("select * from df_notify_report_rel where report_id = %d" % (ids[0],))
        if not(cr.fetchall() == []):
            raise osv.except_osv(_('Error'), _("This report is in use! \n Try to delete first this report from scheduled reports sending."))
        
        list_button = button.search(cr, self._check_perms_uid(cr, uid, context), [('value', '=', button_pattern)], context=context)
        
        tmp_pool = self.pool.get('ir.module.module')
        tmp_module = tmp_pool.search(cr, uid, [('name', '=', 'df_report'), ('state', '=', 'installed')])
        
        if len(tmp_module) > 0 :
            report_builder = self.pool.get('df.report')
            report_builder_result = report_builder.search(cr, self._check_perms_uid(cr, uid, context), [('action_id', '=', list_button[0])])
            if not(report_builder_result == []):
                return report_builder.unlink(cr, self._check_perms_uid(cr, uid, context), report_builder_result)

        button.unlink(cr, self._check_perms_uid(cr, uid, context), list_button)
        return super(df_report_admin, self).unlink(cr, self._check_perms_uid(cr, uid, context), ids)


    def _path2docs(self):
        return addons.get_module_path('df_report_admin') + "/report/"


    def onchange_report_template(self, cr, uid, ids, filename, file, context=None):
        if context is None:
            user_active = self.pool.get('res.users').browse(cr, uid, uid)
            context = {'lang': user_active.context_lang, 'tz': user_active.context_tz, 'uid': uid}
        chopped_name = filename.split('.')
        warning = None
        if chopped_name[len(chopped_name) - 1].upper() != 'RML':
            warning = {
                       'title': _("Error on file extension!"),
                       'message' : _("The file extension is not RML!")
                       }
        if not file:
            return {'file': file}
        else:
            return {'warning': warning,
                    'file': file}


    def generate_report(self, cr, uid, ids, context=None):
        config = self.pool.get('ir.config_parameter')
        url = config.get_param(cr, uid, 'web.base.url', default='http://localhost:8069', context=context)
        printsock = xmlrpclib.ServerProxy(url + '/xmlrpc/report')
        result = self.browse(cr, uid, ids[0])
        object = self.pool.get(result.model)
        ids2 = object.search(cr, uid, [])
        user = self.pool.get('res.users').browse(cr, uid, uid, context=context)


        id_report = printsock.report(cr.dbname, uid, user.password , result.report_name, ids2, {'report_type': result.report_type},
                                      {'lang': user.context_lang, 'tz': False, 'uid': uid, u'active_model': result.model , u'active_ids': ids2})

        time.sleep(5)
        state = False
        attempt = 0
        while not state:
            report = printsock.report_get(cr.dbname, uid, user.password, id_report)
            state = report['state']
            if not state:
                time.sleep(1)
                attempt += 1
                if attempt > 200:
                    print '¡Printing aborted, too long delay!'

        string_pdf = base64.b64decode(report['result'])
        file_pdf = open(self._path2docs() + result.report_name + '.' + result.report_type, 'wb')
        file_pdf.write(string_pdf)
        file_pdf.close()
        return {'success' : True, 'file' : self._path2docs() + result.report_name + '.' + result.report_type}

    def _add_attachment(self, outer, filename):
        ctype, encoding = mimetypes.guess_type(filename)
        if ctype is None or encoding is not None:
            # No guess could be made, or the file is encoded (compressed), so
            # use a generic bag-of-bits type.
            ctype = 'application/octet-stream'
        maintype, subtype = ctype.split('/', 1)

        fp = open(filename, "rb")

        if maintype == 'text':
            # Note: we should handle calculating the charset
            msg = MIMEText(fp.read(), _subtype=subtype)
        elif maintype == 'image':
            msg = MIMEImage(fp.read(), _subtype=subtype)
        elif maintype == 'audio':
            msg = MIMEAudio(fp.read(), _subtype=subtype)
        else:
            msg = MIMEBase(maintype, subtype)
            msg.set_payload(fp.read())
            # Encode the payload using Base64
            encode_base64(msg)
        fp.close()
        # Set the filename parameter
        msg.add_header('Content-Disposition',
                'attachment',
                filename=os.path.basename(filename))
        outer.attach(msg)


    def evaluate_report(self, cr, uid, id_report, msg, context=None):
        result = self.generate_report(cr, uid, [id_report], context=context)
        self._add_attachment(msg, result['file'])
        os.remove(result['file'])
        return True

    def send_to_user(self, cr, uid, id_notify, context=None):
        msg = MIMEMultipart()
        notify = self.pool.get('df.notify.options')
        mail_server = self.pool.get('df.notify.config')
        list_config = mail_server.browse(cr, uid, mail_server.search(cr, uid, []))

        serverconfig = None

        for index in list_config:
            test = False
            try:
                test = mail_server.connect(index.smtp_host, index.smtp_port, index.smtp_user, index.smtp_pass)
            except Exception, e:
                pass
            finally:
                try:
                    if test:
                        test.quit()
                        serverconfig = index
                except Exception:
                    # ignored, just a consequence of the previous exception
                    pass

        found = notify.browse(cr, uid, id_notify)

        stringlist = []

        for item in found.external_user_ids:
            stringlist.append(item.email_address)
        for item in found.internal_user_ids:
            stringlist.append(item.user_email)

        msg['Subject'] = found.notify_name
        msg['From'] = serverconfig.smtp_user

        msg['To'] = COMMASPACE.join(stringlist)

        for item in found.report_ids:
            self.evaluate_report(cr, uid, item.id, msg, context=context)

        smtp_server = mail_server.connect(serverconfig.smtp_host, serverconfig.smtp_port, serverconfig.smtp_user, serverconfig.smtp_pass)
        # Send mail
        try:
            smtp_server.sendmail(serverconfig.smtp_user, stringlist, msg.as_string())
        # Disconnect from server
        finally:
            smtp_server.quit()

        return True

df_report_admin()
