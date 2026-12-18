# -*- coding: utf-8 -*-
##############################################################################
#
#    Desoft OpenERP, Open Source Management Solution for Cuban Enterprise
#    Copyright (C) 2013- Desoft Hlg
#
#    This file is part of the df_hr_recruitment module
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
#    You should have received a copy of the GNU Affero General Public Licensed
#    along with this program.  If not, see <http://www.gnu.org/licenses/>.
#
##############################################################################

from osv import osv
from osv import fields
import tools
from tools.translate import _

class df_mail_compose_message(osv.osv_memory):
    """ inherits from original mails class to override function get_value"""
    _inherit = 'mail.compose.message'

    def get_value(self, cr, uid, model, resource_id, context=None):
        ''' To get values of the resource_id for the model. Override original function
        to fix some translations errors.
        @param model: Object
        @param resource_id: id of a record for which values to be read
        @return: Returns a dictionary
        '''
        if context is None:
            context = {}
        result = super(df_mail_compose_message, self).get_value(cr, uid,  model, resource_id, context=context)
        if model == 'df.hr.recruitment.call' and resource_id:
            model_pool = self.pool.get(model)
            model_pool.write(cr, uid, resource_id, {'state': 'open', }, context=context)
            record_data = model_pool.browse(cr, uid, resource_id, context)
            current_user = self.pool.get('res.users').browse(cr, uid, uid, context)
            current_company=self.pool.get('res.company').browse(cr, uid, current_user.company_id.id, context)
            msg = _("The company %s is offering a position as %s with a salary of %s.For more information contact us through the phone %s, e-mail %s, or visit our website %s.\nStart Date:%s\t\tEnd Date:%s\n%s")%(current_company.name,
                          record_data.job_id.name,
                          record_data.salary,
                          current_company.phone,
                          current_company.email,
                          current_company.website,
                          record_data.start_date,
                          record_data.end_date,
                          current_user.signature
                          )

            if context['lang']=='es_ES':
               msg = _("La empresa %s está ofertando un cargo de %s con un salario de %s. ") %(current_company.name,
                          record_data.job_id.position_id.name,
                          record_data.salary)
               if (current_company.phone or current_company.email or current_company.website):
                   msg += _("Para más información contáctenos a través de:\n")
                   if current_company.phone: msg += _("Teléfono: %s\n")%(current_company.phone)
                   if current_company.email: msg += _("Correo electrónico: %s\n")%(current_company.email)
                   if current_company.website: msg += _("Sitio web: %s\n")%(current_company.website)
               msg += ("\nFecha de inicio: %s\tFecha de fin: %s\n%s")%(record_data.start_date, record_data.end_date or "No definida", current_user.signature)
            source_obj=self.pool.get('df.hr.recruitment.source')
            source_ids=source_obj.search(cr,uid,[])
            address_to=""
            for source in source_obj.browse(cr,uid, source_ids, context):
                if source.email:
                    address_to=source.name+"<"+source.email+">"+','+address_to

            result.update({
                    'email_from':current_user.user_email or False,
                    'email_to': address_to,
                    'subject': record_data.name,
                    'body_text': msg,
                    'res_id': resource_id,
                    'model': model,
                    'email_cc': False,
                    'email_bcc': False,
                    'reply_to': False,
                })
        return result


# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
