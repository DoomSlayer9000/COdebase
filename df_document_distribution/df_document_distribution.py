from osv import osv
from osv import fields

import ast
import base64
import datetime
import dateutil.parser
import email
import logging
import pytz
import re
import time
import string 
from email.header import decode_header
from email.utils import parsedate
from email.message import Message
from mako.runtime import _inherit_from
from dummy_thread import exit
from lxml import etree
import xml.etree.ElementTree as ET

import tools
from osv import osv
from osv import fields
from tools.translate import _
from openerp import SUPERUSER_ID
from addons.mail.mail_message import mail_message
from addons import mail

_logger = logging.getLogger('mail')
logger = logging.getLogger('fetchmail')

def to_email(text):
    """Return a list of the email addresses found in ``text``"""
    if not text: return []
    return re.findall(r'([^ ,<@]+@[^> ,]+)', text)


class df_document_distribution(osv.osv):
#    _name="docuemnt.distribution"
    _inherit = 'mail.message'

    def create(self, cr, uid, values, context=None):
        if context is None:
            context = {}
        fetchmail_server_id = context.get('fetchmail_server_id')
        if fetchmail_server_id:
            values['fetchmail_server_id'] = fetchmail_server_id
        res = super(df_document_distribution, self).create(cr, uid, values,
                                                          context=context)
        return res

    def schedule_with_attach(self, cr, uid, email_from, email_to, subject, body, model=False, email_cc=None,
                             email_bcc=None, reply_to=False, attachments=None, message_id=False, references=False,
                             res_id=False, subtype='plain', headers=None, mail_server_id=False, auto_delete=False,
                             context=None):
        """Schedule sending a new email message, to be sent the next time the mail scheduler runs, or
           the next time :meth:`process_email_queue` is called explicitly.

           :param string email_from: sender email address
           :param list email_to: list of recipient addresses (to be joined with commas) 
           :param string subject: email subject (no pre-encoding/quoting necessary)
           :param string body: email body, according to the ``subtype`` (by default, plaintext).
                               If html subtype is used, the message will be automatically converted
                               to plaintext and wrapped in multipart/alternative.
           :param list email_cc: optional list of string values for CC header (to be joined with commas)
           :param list email_bcc: optional list of string values for BCC header (to be joined with commas)
           :param string model: optional model name of the document this mail is related to (this will also
                                be used to generate a tracking id, used to match any response related to the
                                same document)
           :param int res_id: optional resource identifier this mail is related to (this will also
                              be used to generate a tracking id, used to match any response related to the
                              same document)
           :param string reply_to: optional value of Reply-To header
           :param string subtype: optional mime subtype for the text body (usually 'plain' or 'html'),
                                  must match the format of the ``body`` parameter. Default is 'plain',
                                  making the content part of the mail "text/plain".
           :param dict attachments: map of filename to filecontents, where filecontents is a string
                                    containing the bytes of the attachment
           :param dict headers: optional map of headers to set on the outgoing mail (may override the
                                other headers, including Subject, Reply-To, Message-Id, etc.)
           :param int mail_server_id: optional id of the preferred outgoing mail server for this mail
           :param bool auto_delete: optional flag to turn on auto-deletion of the message after it has been
                                    successfully sent (default to False)

        """
        print email_from
        if context is None:
            context = {}
        if attachments is None:
            attachments = {}
        attachment_obj = self.pool.get('ir.attachment')
        for param in (email_to, email_cc, email_bcc):
            if param and not isinstance(param, list):
                param = [param]
        msg_vals = {
                'subject': subject,
                'date': time.strftime('%Y-%m-%d %H:%M:%S'),
                'user_id': uid,
                'model': model,
                'res_id': res_id,
                'body_text': body if subtype != 'html' else False,
                'body_html': body if subtype == 'html' else False,
                'email_from': email_from,
                'email_to': email_to and ','.join(email_to) or '',
                'email_cc': email_cc and ','.join(email_cc) or '',
                'email_bcc': email_bcc and ','.join(email_bcc) or '',
                'reply_to': reply_to,
                'message_id': message_id,
                'references': references,
                'subtype': subtype,
                'headers': headers, # serialize the dict on the fly
                'mail_server_id': mail_server_id,
                'state': 'outgoing',
                'auto_delete': auto_delete
            }
        email_msg_id = self.create(cr, uid, msg_vals, context)
        attachment_ids = []
        for key, att in attachments.iteritems():
            user_browse = self.pool.get('res.users').browse(cr, uid, uid)
            document_directory = self.pool.get('document.directory')
            parent_id = document_directory.search(cr, uid, [('name', '=', \
                                                         user_browse.login)])
            mail_folder = document_directory.search(cr, uid, \
             [('name', '=', 'correo'), ('parent_id', '=', parent_id[0])])[0]
            attachment_data = {
                    'name': str(time.strftime('%Y-%m-%d %H:%M:%S') + att.\
                                datas_fname),
                    'datas_fname': str(time.strftime('%Y-%m-%d %H:%M:%S') + \
                                       att.datas_fname),
                    'parent_id': mail_folder,
                    'datas': att.datas,
                    'response_doc_fname': att.response_doc_fname,
                    'classification': att.classification,
                    'db_datas': att.db_datas,

                    'pending_date': att.pending_date,
                    'support': att.support_id.id,
                    'responsible': att.responsible_id.id,
                    'company_id': att.company_id.id,
                    'state': att.state,
                    'location': att.location,
                    'index_content': att.index_content,
                    'issue': att.issue,
                    'means_of_production': att.means_of_production,
                    'store_fname': att.store_fname,
                    'description': att.description,
                    'response_doc': att.response_doc,
                    'user_id': uid,
                    'document_type': att.document_type_id.id,
                    'procedence': att.procedence_id.id,
                    'res_model': self._name,
                    'res_id': email_msg_id,

            }
            if context.has_key('default_type'):
                del context['default_type']
            attachment_ids.append(attachment_obj.create(cr, uid,
                                                    attachment_data, context))
        if attachment_ids:
            self.write(cr, uid, email_msg_id, {'attachment_ids': [(6, 0,
                                            attachment_ids)]}, context=context)
        return email_msg_id

    def send(self, cr, uid, ids, auto_commit=False, context=None):

        if context is None:
            context = {}
        ir_mail_server = self.pool.get('ir.mail_server')
        self.write(cr, uid, ids, {'state': 'outgoing'}, context=context)
#        flag = 0
        for message in self.browse(cr, uid, ids, context=context):
            try:
                varids = ir_mail_server.search(cr, uid, [('create_uid','=', uid)], context=context)
                if varids:
                    attachments = []
    
                    for attach in message.attachment_ids:
                        attachments.append(attach)
    
                    body = message.body_html if message.subtype == 'html' else\
                    message.body_text
                    body_alternative = None
                    subtype_alternative = None
                    if message.subtype == 'html' and message.body_text:
                        # we have a plain text alternative prepared, pass it to
                        # build_message instead of letting it build one
                        body_alternative = message.body_text
                        subtype_alternative = 'plain'
    #                form_mail = ''    
#                    if message.email_from:
#                        from_mail =  message.email_from
#                    else:
#                        
#                        varserver = ir_mail_server.browse(cr, uid, varids, context)
#                        userserver = varserver[0].smtp_user
#                        dirserverdict = string.split(varserver[0].smtp_host, 'smtp.')
#                        from_mail = userserver + '@' + dirserverdict[1] 
                    msg = ir_mail_server.build_email(
#                        email_from=from_mail,
                        email_from= message.email_from,
                        email_to=to_email(message.email_to),
                        subject=message.subject,
                        body=body,
                        body_alternative=body_alternative,
                        email_cc=to_email(message.email_cc),
                        email_bcc=to_email(message.email_bcc),
                        reply_to=message.reply_to,
                        attachments=attachments,
                        message_id=message.message_id,
                        references=message.references,
                        object_id=message.res_id and ('%s-%s' % (message.res_id,
                                                                 message.model)),
                        subtype=message.subtype,
                        subtype_alternative=subtype_alternative,
                        headers=message.headers and ast.literal_eval(
                                                                 message.headers))
                    res = ir_mail_server.send_email(cr, uid, msg,
                                                    mail_server_id=varids[0],
                                                    context=context)
                    if res:
                        message.write({'state': 'sent', 'message_id': res})
                        message_sent = True
                    else:
                        message.write({'state': 'exception'})
                        message_sent = False
    
                    # if auto_delete=True then delete that sent messages as well as
                    # attachments
                    if message_sent and message.auto_delete:
                        self.pool.get('ir.attachment').unlink(cr, uid,
                                          [x.id for x in message.attachment_ids \
                                                if x.res_model == self._name and \
                                                           x.res_id == message.id],
                                                              context=context)
                        message.unlink()
                else:
#                    flag = 1
                    message.write({'state': 'exception'})
                    raise osv.except_osv('Error: ', _("Not create Outgoing Server Mail"))
            except Exception:
#                raise osv.except_osv('Error: ', "Not create Outgoing Server Mail")
#                _logger.exception('failed sending mail.message %s', message.id)
#                if flag !=1:
                message.write({'result': _('Not create Outgoing Server Mail')})

            if auto_commit == True:
                cr.commit()
#        res = super(df_document_distribution, self).send(cr, uid, ids,
#                                        auto_commit=auto_commit, context=None)
        return True
  
#""" esta funciones solo para agregar los token cuando se recibe el mensaje"""
    def parse_message(self, message, save_original=False):
        """Parses a string or email.message.Message representing an
           RFC-2822 email, and returns a generic dict holding the
           message details.

           :param message: the message to parse
           :type message: email.message.Message | string | unicode
           :param bool save_original: whether the returned dict
               should include an ``original`` entry with the base64
               encoded source of the message.
           :rtype: dict
           :return: A dict with the following structure, where each
                    field may not be present if missing in original
                    message::

                    { 'message-id': msg_id,
                      'subject': subject,
                      'from': from,
                      'to': to,
                      'cc': cc,
                      'headers' : { 'X-Mailer': mailer,
                                    #.. all X- headers...
                                  },
                      'subtype': msg_mime_subtype,
                      'body_text': plaintext_body
                      'body_html': html_body,
                      'attachments': [('file1', 'bytes'),
                                       ('file2', 'bytes') }
                       # ...
                       'original': source_of_email,
                    }
        """
        msg_txt = message
        if isinstance(message, str):
            msg_txt = email.message_from_string(message)

        # Warning: message_from_string doesn't always work correctly on unicode,
        # we must use utf-8 strings here :-(
        if isinstance(message, unicode):
            message = message.encode('utf-8')
            msg_txt = email.message_from_string(message)

        message_id = msg_txt.get('message-id', False)
        msg = {}

        if save_original:
            # save original, we need to be able to read the original email sometimes
            msg['original'] = message.as_string() if isinstance(message, Message) \
                                                  else message
            msg['original'] = base64.b64encode(msg['original']) # binary fields are b64

        if not message_id:
            # Very unusual situation, be we should be fault-tolerant here
            message_id = time.time()
            msg_txt['message-id'] = message_id
            _logger.info('Parsing Message without message-id, generating a random one: %s', message_id)
            
        fields = msg_txt.keys()
        msg['id'] = message_id
        msg['message-id'] = message_id
        if 'Subject' in fields:
            if msg_txt.get('Subject') == '':
                msg['subject'] = 'sin asunto'
            else:
                msg['subject'] = mail.mail_message.decode(msg_txt.get('Subject'))
        else:
            msg['subject'] = 'sin asunto'

        if 'Content-Type' in fields:
            msg['content-type'] = msg_txt.get('Content-Type')

        if 'From' in fields:
            msg['from'] = mail.mail_message.decode(msg_txt.get('From') or msg_txt.get_unixfrom())

        if 'To' in fields:
            msg['to'] = mail.mail_message.decode(msg_txt.get('To'))

        if 'Delivered-To' in fields:
            msg['to'] = mail.mail_message.decode(msg_txt.get('Delivered-To'))

        if 'CC' in fields:
            msg['cc'] = self.decode(msg_txt.get('CC'))

        if 'Cc' in fields:
            msg['cc'] = mail.mail_message.decode(msg_txt.get('Cc'))

        if 'Reply-To' in fields:
            msg['reply'] = mail.mail_message.decode(msg_txt.get('Reply-To'))

        if 'Date' in fields:
            try:
                date_hdr = mail.mail_message.decode(msg_txt.get('Date'))
                parsed_date = dateutil.parser.parse(date_hdr, fuzzy=True)
                if parsed_date.utcoffset() is None:
                    # naive datetime, so we arbitrarily decide to make it
                    # UTC, there's no better choice. Should not happen,
                    # as RFC2822 requires timezone offset in Date headers.
                    stored_date = parsed_date.replace(tzinfo=pytz.utc)
                else:
                    stored_date = parsed_date.astimezone(pytz.utc)
            except Exception:
                _logger.warning('Failed to parse Date header %r in incoming mail '
                                'with message-id %r, assuming current date/time.',
                                msg_txt.get('Date'), message_id)
                stored_date = datetime.datetime.now()
                
            msg['date'] = stored_date.strftime("%Y-%m-%d %H:%M:%S")

        if 'Content-Transfer-Encoding' in fields:
            msg['encoding'] = msg_txt.get('Content-Transfer-Encoding')

        if 'References' in fields:
            msg['references'] = msg_txt.get('References')

        if 'In-Reply-To' in fields:
            msg['in-reply-to'] = msg_txt.get('In-Reply-To')

        msg['headers'] = {}
        root={}
        if msg_txt.get('xml_token') != None:
            root = ET.fromstring(msg_txt.get('xml_token'))
        tokendit=[]
        for child in root:
            token={} 
            for children in child:
                token[children.tag]= children.text
            tokendit.append(token)
        msg['subtype'] = 'plain'
        for item in msg_txt.items():
            if item[0].startswith('X-'):
                msg['headers'].update({item[0]: item[1]})
        if not msg_txt.is_multipart() or 'text/plain' in msg.get('content-type', ''):
            encoding = msg_txt.get_content_charset()
            body = tools.ustr(msg_txt.get_payload(decode=True), encoding, errors='replace')
            if 'text/html' in msg.get('content-type', ''):
                msg['body_html'] =  body
                msg['subtype'] = 'html'
                body = tools.html2plaintext(body)
            msg['body_text'] = tools.ustr(body, encoding, errors='replace')

        attachments = []
        if msg_txt.is_multipart() or 'multipart/alternative' in msg.get('content-type', ''):
            body = ""
            if 'multipart/alternative' in msg.get('content-type', ''):
                msg['subtype'] = 'alternative'
            else:
                msg['subtype'] = 'mixed'
            aux = 0
            for part in msg_txt.walk():
                if part.get_content_maintype() == 'multipart':
                    continue
                encoding = part.get_content_charset()
                filename = part.get_filename()
                if part.get_content_maintype()=='text':
                    content = part.get_payload(decode=True)
                    if filename:
                        if not tokendit:
                            attachments.append((filename, content))
                        else:
                            attachments.append((filename, content, tokendit.pop(aux)))
                    content = tools.ustr(content, encoding, errors='replace')
                    if part.get_content_subtype() == 'html':
                        msg['body_html'] = content
                        msg['subtype'] = 'html' # html version prevails
                        body = tools.ustr(tools.html2plaintext(content))
                        body = body.replace('&#13;', '')
                    elif part.get_content_subtype() == 'plain':
                        body = content
                elif part.get_content_maintype() in ('application', 'image'):
                    if filename :
                        if not tokendit:
                            attachments.append((filename,part.get_payload(decode=True)))
                        else:
                            attachments.append((filename,part.get_payload(decode=True),tokendit.pop(aux)))
                        
                    else:
                        res = part.get_payload(decode=True)
                        body += tools.ustr(res, encoding, errors='replace')

            msg['body_text'] = body
        msg['attachments'] = attachments
        # for backwards compatibility:
        msg['body'] = msg['body_text']
        msg['sub_type'] = msg['subtype'] or 'plain'
        return msg

    # XXX to review - how to determine action to use?
    def open_attachment(self, cr, uid, ids, context=None):
        action_data = False
        action_pool = self.pool.get('ir.actions.act_window')
        message = self.browse(cr, uid, ids, context=context)[0]
        att_ids = [x.id for x in message.attachment_ids]
        action_ids = action_pool.search(cr, uid, [('res_model', '=', 'ir.attachment')])
        if action_ids:
            action_data = action_pool.read(cr, uid, action_ids[0], context=context)
            action_data.update({
                'name': _("Message attachments"),
                'target': 'new',
                'domain': [('id','in',att_ids)],
                'nodestroy': True
                })
        return action_data
    
    def reply(self, cr, uid, ids, context=None):
        action_data = False
        if ids:
            model = 'mail.compose.message'
            ir_act_window = self.pool.get('ir.actions.act_window')
            action_ids = ir_act_window.search(cr, uid, [('res_model', '=', model)])
            if action_ids:
                action_data = ir_act_window.read(cr, uid, action_ids[0], context=context)
                action_data.update({
                    'nodestroy': True,
                    'context': {'mail.compose.message.mode':'reply', 'message_id':context.get('active_id')}
                    })
        return action_data
  

df_document_distribution()


class df_distribution_compose_message(osv.osv_memory):

    _inherit = 'mail.compose.message'
    _description = 'E-mail composition wizard'

    def send_mail(self, cr, uid, ids, context=None):
        '''Process the wizard contents and proceed with sending the corresponding
           email(s), rendering any template patterns on the fly if needed.
           If the wizard is in mass-mail mode (context['mail.compose.message.mode'] is
           set to ``'mass_mail'``), the resulting email(s) are scheduled for being
           sent the next time the mail.message scheduler runs, or the next time
           ``mail.message.process_email_queue`` is called.
           Otherwise the new message is sent immediately.

           :param dict context: several context values will modify the behavior
                                of the wizard, cfr. the class description.
        '''
        
        if context is None:
            context = {}
        mail_message = self.pool.get('mail.message')
        attachment_obj = self.pool.get('ir.attachment')
        ir_mail_server = self.pool.get('ir.mail_server')
        for mail in self.browse(cr, uid, ids, context=context):
            attachment = {}
            form_mail = ''
            varids = ir_mail_server.search(cr, uid, [('create_uid','=', uid)], context=context) 
            if mail.email_from:
                from_mail = mail.email_from
            else:
                userserver = False
                varserver = ir_mail_server.browse(cr, uid, varids, context)
                if len(varserver) <= 0:
                    raise osv.except_osv('Error: ', _("Not create or configurated Outgoing Server Mail"))
                else:
                    userserver = varserver[0].smtp_user
                if userserver == False:
                    raise osv.except_osv('Error: ', _("Not create or configurated Outgoing Server Mail"))
                dirserverdict = string.split(varserver[0].smtp_host, 'smtp.')
                if len(dirserverdict) <= 1:
                    raise osv.except_osv('Error: ', _("Invalid Outgoing Server Mail configuration"))
                from_mail = userserver + '@' + dirserverdict[1]

            for attach in mail.attachment_ids:
                attachment[attach.name] = attach
            references = None
            headers = {}

            body = mail.body_html if mail.subtype == 'html' else mail.body_text

            # Reply Email
            if context.get('mail.compose.message.mode') == 'reply' and mail.message_id:
                references = (mail.references or '') + " " + mail.message_id
                headers['In-Reply-To'] = mail.message_id

            if context.get('mail.compose.message.mode') == 'mass_mail':
                # Mass mailing: must render the template patterns
                if context.get('active_ids') and context.get('active_model'):
                    active_ids = context['active_ids']
                    active_model = context['active_model']
                else:
                    active_model = mail.model
                    active_model_pool = self.pool.get(active_model)
                    active_ids = active_model_pool.search(cr, uid, ast.literal_eval(mail.filter_id.domain), context=ast.literal_eval(mail.filter_id.context))

                for active_id in active_ids:
                    subject = self.render_template(cr, uid, mail.subject, active_model, active_id)
                    rendered_body = self.render_template(cr, uid, body, active_model, active_id)
#                    email_from = self.render_template(cr, uid, mail.email_from, active_model, active_id)
                    email_from = from_mail
                    email_to = self.render_template(cr, uid, mail.email_to, active_model, active_id)
                    email_cc = self.render_template(cr, uid, mail.email_cc, active_model, active_id)
                    email_bcc = self.render_template(cr, uid, mail.email_bcc, active_model, active_id)
                    if mail.reply_to:
                        reply_to = self.rnder_template(cr, uid, mail.reply_to, active_model, active_id)
                    else:
                        reply_to = from_mail 
                    # in mass-mailing mode we only schedule the mail for sending, it will be 
                    # processed as soon as the mail scheduler runs.
                    mail_message.schedule_with_attach(cr, uid, email_from, to_email(email_to), subject, rendered_body,
                        model=mail.model, email_cc=to_email(email_cc), email_bcc=to_email(email_bcc), reply_to=reply_to,
                        attachments=attachment, references=references, res_id=active_id,
                        subtype=mail.subtype, headers=headers, context=context)
            else:
                # normal mode - no mass-mailing
                if mail.reply_to:
                    reply_to = reply_to
                else:
                    reply_to = from_mail 
                msg_id = mail_message.schedule_with_attach(cr, uid, from_mail, to_email(mail.email_to), mail.subject, body,
                    model=mail.model, email_cc=to_email(mail.email_cc), email_bcc=to_email(mail.email_bcc), reply_to =reply_to,
                    attachments=attachment, references=references, res_id=int(mail.res_id),
                    subtype=mail.subtype, headers=headers, context=context)
                # in normal mode, we send the email immediately, as the user expects us to (delay should be sufficiently small)
             
                mail_message.send(cr, uid, [msg_id], context=context)

        return {'type': 'ir.actions.act_window_close'}
df_distribution_compose_message()


class df_document_ir_mail(osv.osv):
    _inherit = 'ir.mail_server'

    def build_email(self, email_from, email_to, subject, body, email_cc=None, email_bcc=None, reply_to=False,
               attachments=None, att_xml_token=None, message_id=None, references=None, object_id=False, subtype='plain', headers=None,
               body_alternative=None, subtype_alternative='plain'):
        attachs = []
        for attach in attachments:
            attachs.append((attach.datas_fname, base64.b64decode(attach.datas)))
        msg = super(df_document_ir_mail, self).build_email(email_from, email_to, subject, body, email_cc, email_bcc, reply_to,
               attachs, message_id, references, object_id, subtype, headers,
               body_alternative, subtype_alternative)
        

        xml="<documents>"
        for att in attachments:
            xml = xml + str(att.xml_token)
        xml = xml + str("</documents>")
        msg['xml_token']= xml
        return msg

df_document_ir_mail()

class df_document_fetchmail(osv.osv):
    _inherit = 'fetchmail.server'
    _columns = {
      'object_id': fields.many2one('ir.model', "Create a New Record", required=False, help="Process each incoming mail as part of a conversation "
                                                                                             "corresponding to this document type. This will create "
                                                                                             "new documents for new conversations, or attach follow-up "
                                                                                             "emails to the existing conversations (documents)."),        
    }
    def onchange_server_type(self, cr, uid, ids, server_type=False, ssl=False, object_id=False):
        port = 0
        values = {}
        if server_type == 'pop':
            port = ssl and 995 or 110
        elif server_type == 'imap':
            port = ssl and 993 or 143
        else:
            values['server'] = ''
        values['port'] = port
        return {'value':values}
    def create(self, cr, uid, vals, context={}):
        model_fetch = self.pool.get('ir.model').search(cr, uid, [('model','=', 'df.document.distmailthread' )], context=context)
        vals['object_id']= model_fetch[0]
        res_id = super(df_document_fetchmail, self).create(cr, uid, vals, context)
        return res_id 

    def fetch_only_mails_user(self, cr, uid, context=None):
        ids = self.search(cr, uid, [('create_uid','=', uid)],context=context)
        return self.fetch_mail(cr, uid, ids, context=context)
    
    def fetch_mail(self, cr, uid, ids, context=None):
        """WARNING: meant for cron usage only - will commit() after each email!"""
        if context is None or isinstance(context, list):
            context = {}
        mail_thread = self.pool.get('mail.thread')
        action_pool = self.pool.get('ir.actions.server')
        for server in self.browse(cr, uid, ids, context=context):
            serveraux = self.search(cr, uid,[('id','in',ids), ('create_uid','=',uid)] ,context=context)
            if serveraux != ids:
                return True
            logger.info('start checking for new emails on %s server %s', server.type, server.name)
            context.update({'fetchmail_server_id': server.id, 'server_type': server.type})
            #TODO: Mostrar mensaje de error si no hay servidores
            count = 0
            imap_server = False
            pop_server = False
            if server.type == 'imap':
                try:
                    imap_server = server.connect()
                    imap_server.select()
                    result, data = imap_server.search(None, '(UNSEEN)')
                    for num in data[0].split():
                        result, data = imap_server.fetch(num, '(RFC822)')
                        imap_server.store(num, '-FLAGS', '\\Seen')
                        res_id = mail_thread.message_process(cr, uid, server.object_id.model, data[0][1],
                                                             save_original=server.original,
                                                             strip_attachments=(not server.attach),
                                                             context=context)
                        if res_id and server.action_id:
                            action_pool.run(cr, uid, [server.action_id.id], {'active_id': res_id, 'active_ids': [res_id], 'active_model': server.object_id.model})
                        imap_server.store(num, '+FLAGS', '\\Seen')
                        cr.commit()
                        count += 1
                    logger.info("fetched/processed %s email(s) on %s server %s", count, server.type, server.name)
                except Exception, e:
                    logger.exception("Failed to fetch mail from %s server %s", server.type, server.name)
                finally:
                    if imap_server:
                        imap_server.close()
                        imap_server.logout()
            elif server.type == 'pop':
                try:
                    pop_server = server.connect()
                    (numMsgs, totalSize) = pop_server.stat()
                    pop_server.list()
                    for num in range(1, numMsgs + 1):
                        (header, msges, octets) = pop_server.retr(num)
                        msg = '\n'.join(msges)
                        res_id = mail_thread.message_process(cr, uid, server.object_id.model,
                                                             msg,
                                                             save_original=server.original,
                                                             strip_attachments=(not server.attach),
                                                             context=context)
                        if res_id and server.action_id:
                            action_pool.run(cr, uid, [server.action_id.id], {'active_id': res_id, 'active_ids': [res_id], 'active_model': server.object_id.model})
                        pop_server.dele(num)
                        cr.commit()
                    logger.info("fetched/processed %s email(s) on %s server %s", numMsgs, server.type, server.name)
                except Exception, e:
                    logger.exception("Failed to fetch mail from %s server %s", server.type, server.name)
                finally:
                    if pop_server:
                        pop_server.quit()
            server.write({'date': time.strftime(tools.DEFAULT_SERVER_DATETIME_FORMAT)})
        return True

class df_document_distribution_mail_thread(osv.osv):
    _name = 'df.document.distmailthread'
    _inherit = 'mail.thread'
    _columns = {
        'name':fields.char('name', size=64, required=False, readonly=False),
        'partner_id':fields.many2one('res.partner', 'Partner', select=1),
                    }
    
    """esta funcion es solo para agregar el xml al arreglo de append"""
    def message_append_dict(self, cr, uid, ids, msg_dict, context=None):
        
        """Creates a new mail.message attached to the given threads (``ids``),
           with the contents of ``msg_dict``, by calling ``message_append``
           with the mail details. All attachments in msg_dict will be
           attached to the object record as well as to the actual
           mail message.

           :param dict msg_dict: a map containing the email details and
                                 attachments. See ``message_process()`` and
                                ``mail.message.parse()`` for details on
                                the dict structure.
           :param dict context: if a ``thread_model`` value is present
                                in the context, its value will be used
                                to determine the model of the thread to
                                update (instead of the current model).
        """
        
        if msg_dict.get('reply'):
            reply = msg_dict.get('reply')
        else:
            reply = msg_dict.get('from')
        return self.message_append(cr, uid, ids,
                            subject = msg_dict.get('subject'),
                            body_text = msg_dict.get('body_text'),
                            email_to = msg_dict.get('to'),
                            email_from = msg_dict.get('from'),
                            email_cc = msg_dict.get('cc'),
                            email_bcc = msg_dict.get('bcc'),
                            reply_to = reply,
                            email_date = msg_dict.get('date'),
                            message_id = msg_dict.get('message-id'),
                            references = msg_dict.get('references')\
                                      or msg_dict.get('in-reply-to'),
                            attachments = msg_dict.get('attachments'),
                            body_html= msg_dict.get('body_html'),
                            subtype = msg_dict.get('subtype'),
                            headers = msg_dict.get('headers'),
                            original = msg_dict.get('original'),
                            context = context)
        
    """Esta funcion es para agregar el token al mensaje"""        
    def message_append(self, cr, uid, threads, subject, body_text=None, email_to=False,
                email_from=False, email_cc=None, email_bcc=None, reply_to=None,
                email_date=None, message_id=False, references=None,
                attachments=None, body_html=None, subtype=None, headers=None,
                original=None, context=None):
        """Creates a new mail.message attached to the current mail.thread,
           containing all the details passed as parameters.  All attachments
           will be attached to the thread record as well as to the actual
           message.
           If only the ``threads`` and ``subject`` parameters are provided,
           a *event log* message is created, without the usual envelope
           attributes (sender, recipients, etc.). 

        :param threads: list of thread ids, or list of browse_records representing
                        threads to which a new message should be attached
        :param subject: subject of the message, or description of the event if this
                        is an *event log* entry.
        :param email_to: Email-To / Recipient address
        :param email_from: Email From / Sender address if any
        :param email_cc: Comma-Separated list of Carbon Copy Emails To addresse if any
        :param email_bcc: Comma-Separated list of Blind Carbon Copy Emails To addresses if any
        :param reply_to: reply_to header
        :param email_date: email date string if different from now, in server timezone
        :param message_id: optional email identifier
        :param references: optional email references
        :param body_text: plaintext contents of the mail or log message
        :param body_html: html contents of the mail or log message
        :param subtype: optional type of message: 'plain' or 'html', corresponding to the main
                        body contents (body_text or body_html).
        :param headers: mail headers to store
        :param dict attachments: map of attachment filenames to binary contents, if any.
        :param str original: optional full source of the RFC2822 email, for reference
        :param dict context: if a ``thread_model`` value is present
                             in the context, its value will be used
                             to determine the model of the thread to
                             update (instead of the current model).
        """
        if context is None:
            context = {}
        if attachments is None:
            attachments = {}

        if email_date:
            edate = parsedate(email_date)
            if edate is not None:
                email_date = time.strftime('%Y-%m-%d %H:%M:%S', edate)

        if all(isinstance(thread_id, (int, long)) for thread_id in threads):
            model = context.get('thread_model') or self._name
            model_pool = self.pool.get(model)
            threads = model_pool.browse(cr, uid, threads, context=context)

        ir_attachment = self.pool.get('ir.attachment')
        mail_message = self.pool.get('mail.message')
        for thread in threads:
            to_attach = []
            for attachment in attachments:
                if len(attachment) == 2:
                    fname, fcontent = attachment
                    token ={}
                else:
                    fname, fcontent, token = attachment
                if isinstance(fcontent, unicode):
                    fcontent = fcontent.encode('utf-8')
                data_attach = {
                    'name': str(time.strftime('%Y-%m-%d %H:%M:%S')+fname),
                    'datas': base64.b64encode(str(fcontent)),
                    'datas_fname': str(time.strftime('%Y-%m-%d %H:%M:%S')+fname),
                    'description': _('Mail attachment'),
                    'res_model': thread._name,
                    'res_id': thread.id,
                    'xml_token': token
                }
                to_attach.append(ir_attachment.create(cr, uid, data_attach, context=context))
          
            partner_id = hasattr(thread, 'partner_id') and (thread.partner_id and thread.partner_id.id or False) or False
            if not partner_id and thread._name == 'res.partner':
                partner_id = thread.id
            data = {
                'subject': subject,
                'user_id': uid,
                'model' : thread._name,
                'partner_id': partner_id,
                'res_id': thread.id,
                'date': time.strftime('%Y-%m-%d %H:%M:%S'),
                'message_id': message_id,
                'body_text': body_text or (hasattr(thread, 'description') and thread.description or False),
                'attachment_ids': [(6, 0, to_attach)],
                'state' : 'received',
            }

            if email_from:
                for param in (email_to, email_cc, email_bcc):
                    if isinstance(param, list):
                        param = ", ".join(param)
                data = {
                    'subject': subject or _('History'),
                    'user_id': uid,
                    'model' : thread._name,
                    'res_id': thread.id,
                    'date': email_date or time.strftime('%Y-%m-%d %H:%M:%S'),
                    'body_text': body_text,
                    'email_to': email_to,
                    'email_from': email_from or \
                        (hasattr(thread, 'user_id') and thread.user_id and thread.user_id.user_email),
                    'email_cc': email_cc,
                    'email_bcc': email_bcc,
                    'partner_id': partner_id,
                    'references': references,
                    'message_id': message_id,
                    'attachment_ids': [(6, 0, to_attach)],
                    'state' : 'received',
                    'body_html': body_html,
                    'subtype': subtype,
                    'headers': headers,
                    'reply_to': reply_to,
                    'original': original,
                }
            mail_message.create(cr, uid, data, context=context)            
        return True        

df_document_distribution_mail_thread()


class df_document_attach(osv.osv):
    _inherit = 'ir.attachment'
    _columns = {
            'xml_token': fields.text('Xml', size=150),
     }   
    def create(self, cr, uid, vals, context=None):
        if "xml_token" in vals:
            if isinstance(vals["xml_token"], tuple or list):
                for key in vals["xml_token"].iterkeys():
    #                if not key == 'res_model' :
                        if not key == 'res_id':
                            if  key == 'pending_date':
                                vals[key] = time.strftime('%Y-%m-%d %H:%M:%S')
                            else:
                                if  key == 'responsible':
                                    vals[key] = 0
                                else:
                                    vals[key] = vals["xml_token"].get(key)
                del vals['xml_token']
        else:
            xml = "<document>"

            for key in vals.iterkeys():
                if  key == 'index_content' or key == 'db_datas'\
                                            or key == 'datas':
                    continue
                xml = xml + "<" + str(key) + ">" + str(vals[key]) + "</" +\
                str(key) + ">"
            vals['xml_token'] = xml + "</document>"
        vals['name'] = vals['datas_fname']
        
        new_doc = super(df_document_attach, self).create(cr, uid, vals,
                                                       context=context)
        return new_doc    
    
df_document_attach()    





