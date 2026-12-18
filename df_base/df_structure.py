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

from osv import osv, fields, orm
from tools.translate import _
import tools
import os


class df_company_category(osv.osv):
    _name = "df.company.category"
    _description = "company classification"
    _columns = {
        'code':
            fields.char('Code', size=8, required=True,
                        help="Code of three upper case characters from A to Z"),
        'name':
            fields.char('Name', size=255, required=True)
    }
    
    def unlink(self, cr, uid, ids, context=None):
        company = self.pool.get('res.company').search(cr, uid, [('category','=',ids)])
        companies = self.pool.get('res.company').browse(cr, uid, company, context=context) 
        if companies:
            raise osv.except_osv(_("Warning"),_("You can not delete because this category associated company"))
        return super(df_company_category, self).unlink(cr, uid, ids, context)
    
    _sql_constraints = [         
         ('name_uniq', 'unique (name)',
            'The name must be unique!.'),
        ('code_uniq', 'unique (code)',
            'The code must be unique!.')
         ]

df_company_category()

class res_company(osv.osv):
    _name = "res.company"
    _inherit = "res.company"
    _description = "Desoft company structure representations"
#    _parent_store = True

    def _get_address_data(self, cr, uid, ids, field_names, arg, context=None):
        return super(res_company, self)._get_address_data(cr, uid, ids,
                                                field_names, arg, context)

    def _set_address_data(self, cr, uid, company_id, name,
        value, arg, context=None):
        return super(res_company, self)._set_address_data(cr, uid,
                                    company_id, name, value, arg, context)

    def _get_descendants(self, cr, uid, ids, prop, unknow_none,
                         context=None):
        result = {}
        for company in self.browse(cr, uid, ids, context=context):
            result[company.id] = [chield.id for chield in company.child_ids] or []
#            self.search(cr, uid, [
#                                ('parent_left', '>', company.parent_left),
#                                ('parent_right', '<', company.parent_right)],
#                                     context=context)
        return result

    _columns = {
#        'parent_left': fields.integer('Parent Left', select=True),
#        'parent_right': fields.integer('Parent Right', select=True),
        'parent_id': fields.many2one('res.company', 'Parent Company',
                                     select=True, ondelete='cascade',
                                     help="Company at which is subordinated to the company in question."),
        'descendants':
                fields.function(_get_descendants, type='text',
                                        string="Descendants"),
        'code':
            fields.char('Code', size=4, help="Company code formed by 4 digits."),
        'category':
            fields.many2one('df.company.category', 'Category'),
        'nae':
            fields.char('NAE', size=5,
                        help="Economic Activity Number.\n"
                            "Formed by section and class "
                            "where section is a letter form A to R "
                            "and class is a 4 digits number.\n"
                            "Examples: A0110, J6022, R9711."
                        ),
        'reup_code':
            fields.related('partner_id', 'reup_code', type='char', size=15,
                            string='REEUP',
                    help="State registration of companies and budgeted units"),
        'nit_code':
            fields.related('partner_id', 'nit_code', type='char', size=15,
                            string='NIT', help="Tax identification number",),
        'website':
            fields.related('partner_id', 'website', size=256, type='char',
                                                string="Website"),
        'number':
            fields.function(_get_address_data, fnct_inv=_set_address_data,
                        size=8, type='char', string="Number", multi='address'),
        'street2':
            fields.function(_get_address_data, fnct_inv=_set_address_data,
                    size=128, type='char', string="Street 2", multi='address'),
        'street3':
            fields.function(_get_address_data, fnct_inv=_set_address_data,
                    size=128, type='char', string="Street 3", multi='address'),
        'municipality_id':
            fields.function(_get_address_data, fnct_inv=_set_address_data,
                    type='many2one', domain="[('state_id','=',state_id)]",
                    relation='df.municipality', string="Municipality",
                    multi='address'),
        'phone':
            fields.function(_get_address_data, fnct_inv=_set_address_data,
                    size=64, type='char', string="Phone", multi='address'),
        'phone2':
            fields.function(_get_address_data, fnct_inv=_set_address_data,
                    size=64, type='char', string="Phone 2", multi='address'),
        'phone3':
            fields.function(_get_address_data, fnct_inv=_set_address_data,
                    size=64, type='char', string="Phone 3", multi='address'),
        'vat': fields.related('partner_id', 'vat', string="Tax ID",
                        type="char", size=32, help="Value Added Tax number."),
        'company_registry': fields.char('Company Registry', size=64, 
                                        help="Registration Code of marketing license. Consisting of letters and numbers. Example: G079137000"),
        'partner_id': fields.many2one('res.partner', 'Partner', required=False, ondelete='set null'),
    }    

    def create(self, cr, uid, vals, context=None):
        if not vals.get('partner_id', False):
            vals['customer'] = False 
            obj_partner = self.pool.get('res.partner')
            partner_id = obj_partner.create(cr, uid, {'name': vals['name'], 'customer':vals['customer'] }, context=context)
            vals.update({'partner_id': partner_id})
            self.cache_restart(cr)
            company_id = super(res_company, self).create(cr, uid, vals, context=context)
            obj_partner.write(cr, uid, partner_id, {'company_id': company_id}, context=context)
            return company_id  
        else:
            return super(res_company, self).create(cr, uid, vals, context=context)

    def unlink(self, cr, uid, ids, context={}):
  
        pool = self.pool.get('res.users')
        companies_ids = [active_user.company_id.id for active_user in pool.browse(cr, uid,[uid])]
        if orm.intersect(companies_ids,ids):
            raise osv.except_osv(_('Message: '),_('You can not delete the active company.'))
        
        descendance = []
        for desc in self.search(cr, uid, [('id','in',ids)], context=context):        
            descendance = descendance + self._get_company_children(cr,uid,desc)
            
        partner_obj = self.pool.get('res.partner') 
        company_partnes = partner_obj.search(cr, uid, [('company_id.id', 'in', descendance)], context=context)
                    
        if len(company_partnes):
            try:
                for partner in company_partnes:
                    cr.execute('DELETE FROM res_partner WHERE id=%s', (partner,))
                return super(res_company, self).unlink(cr, uid, ids, context)
            except:
                raise osv.except_osv(_('Message: '),_('You can not delete the association partner.'))
        else:
            return super(res_company, self).unlink(cr, uid, ids, context)        
    
    
    def on_change_country(self, cr, uid, ids, country_id, state_id,
                                                municipality_id, context=None):
        address = self.pool.get('res.partner.address')
        return address.on_change_country(cr, uid, ids, country_id,
                                    state_id, municipality_id, context=context)

    def on_change_state(self, cr, uid, ids, country_id, state_id,
                                                municipality_id, context=None):
        address = self.pool.get('res.partner.address')
        return address.on_change_state(cr, uid, ids, country_id,
                                    state_id, municipality_id, context=context)

    def on_change_municipality(self, cr, uid, ids, country_id, state_id,
                                                municipality_id, context=None):
        address = self.pool.get('res.partner.address')
        return address.on_change_municipality(cr, uid, ids, country_id,
                                    state_id, municipality_id, context=context)

    def onchange_street(self, cr, uid, ids, street, context=None):
        address = self.pool.get('res.partner.address')
        return address.onchange_street(cr, uid, ids, street, context=context)

    def onchange_street2(self, cr, uid, ids, street2, context=None):
        address = self.pool.get('res.partner.address')
        return address.onchange_street2(cr, uid, ids, street2,
                                                              context=context)

    def on_change_header(self, cr, uid, ids, phone, phone2, phone3, email,
        fax, website, context=None):
        values = {}
        val = []
        if phone:
            val.append(_('Phone: ') + phone)
        else:
            values['phone2'] = ''
            values['phone3'] = ''
        if phone2:
            val.append(_('Phone 2: ') + phone2)
        else:
            values['phone3'] = ''
        if phone3:
            val.append(_('Phone 3: ') + phone3)
        if fax:
            val.append(_('Fax: ') + fax)
        if website:
            val.append(_('Website: ') + website)
        values['rml_footer1'] = ' | '.join(val)
        return {'value': values}

#    mail = _('Mail:')    
#       
#    _header_main = """
#    <header>
#        <pageTemplate>
#            <frame id="first" x1="1.3cm" y1="2.5cm" height="%s"
#            width="19.0cm"/>
#                <pageGraphics>
#                    <!-- You Logo - Change X,Y,Width and Height -->
#                    <image x="1.3cm" y="%s" height="40.0" >[[ company.logo or
#                    removeParentNode('image') ]]</image>
#                    <setFont name="DejaVu Sans" size="8"/>
#                    <fill color="black"/>
#                    <stroke color="black"/>
#                    <lines>1.3cm %s 20cm %s</lines>
#
#                    <drawRightString x="20cm" y="%s">[[ company.rml_header1 ]]
#                    </drawRightString>
#
#                    <drawString x="1.3cm" y="%s">[[ company.partner_id.name ]]
#                    </drawString>
#                    <drawString x="1.3cm" y="%s">[[ company.partner_id.address
#                    and company.partner_id.address[0].street or  '' ]
#                    </drawString>
#                    <drawString x="1.3cm" y="%s">[[ company.partner_id.address
#                    and company.partner_id.address[0].zip or '' ]]
#                    [[ company.partner_id.address and company.partner_id.
#                    address[0].city or '' ]] - [[ company.partner_id.address
#                    and company.partner_id.address[0].country_id and company.
#                    partner_id.address[0].country_id.name  or '']]</drawString>
#                    <drawString x="1.3cm" y="%s">Phone:</drawString>
#                    <drawString x="1.3cm" y="%s">Phone 2:</drawString>
#                    <drawString x="1.3cm" y="%s">Phone 3:</drawString>
#                    <drawRightString x="7cm" y="%s">[[ company.partner_id.
#                    address and company.partner_id.address[0].phone or '' ]]
#                    </drawRightString>
#                    <drawRightString x="7cm" y="%s">[[ company.partner_id.
#                    address and company.partner_id.address[0].phone2 or '' ]]
#                    </drawRightString>
#                    <drawRightString x="7cm" y="%s">[[ company.partner_id.
#                    address and company.partner_id.address[0].phone3 or '' ]]
#                    </drawRightString>
#                    <drawString x="1.3cm" y="%s">"""+ mail +"""</drawString>
#                    <drawRightString x="7cm" y="%s">[[ company.partner_id.
#                    address and company.partner_id.address[0].email or '' ]]
#                    </drawRightString>
#                    <lines>1.3cm %s 7cm %s</lines>
#
#                    <!--page bottom-->
#
#                    <lines>1.2cm 2.15cm 19.9cm 2.15cm</lines>
#
#                    <drawCentredString x="10.5cm" y="1.7cm">[[ company.
#                    rml_footer1 ]]</drawCentredString>
#                    <drawCentredString x="10.5cm" y="1.25cm">[[ company.
#                    rml_footer2 ]]</drawCentredString>
#                    <drawCentredString x="10.5cm" y="0.8cm">Contact :
#                    [[ user.name ]] - Page: <pageNumber/></drawCentredString>
#            </pageGraphics>
#        </pageTemplate>
#    </header>"""
    
#    _header_a4 = _header_main 
#    _header_letter = _header_main

#    def onchange_paper_format(self, cr, uid, ids, paper_format, context=None):
#        if paper_format == 'us_letter':
#            return {'value': {'rml_header': self._header_letter}}
#        return {'value': {'rml_header': self._header_a4}}


    _header_main = """
    <header>
        <pageTemplate>
            <frame id="first" x1="1.3cm" y1="2.5cm" height="%s" width="19.0cm"/>
            <pageGraphics>
                <!-- You Logo - Change X,Y,Width and Height -->
                <image x="1.3cm" y="%s" height="40.0" >[[ company.logo or removeParentNode('image') ]]</image>
                <setFont name="DejaVu Sans" size="8"/>
                <fill color="black"/>
                <stroke color="black"/>
                <lines>1.3cm %s 20cm %s</lines>
    
                <drawRightString x="20cm" y="%s">[[ company.rml_header1 ]]</drawRightString>
    
    
                <drawString x="1.3cm" y="%s">[[ company.partner_id.name ]]</drawString>
                <drawString x="1.3cm" y="%s">[[ company.partner_id.address and company.partner_id.address[0].street or  '' ]]</drawString>
                <drawString x="1.3cm" y="%s">[[ company.partner_id.address and company.partner_id.address[0].zip or '' ]] [[ company.partner_id.address and company.partner_id.address[0].city or '' ]] - [[ company.partner_id.address and company.partner_id.address[0].country_id and company.partner_id.address[0].country_id.name  or '']]</drawString>
                <drawString x="1.3cm" y="%s">Phone:</drawString>
                <drawRightString x="7cm" y="%s">[[ company.partner_id.address and company.partner_id.address[0].phone or '' ]]</drawRightString>
                <drawString x="1.3cm" y="%s">"""+_('Mail:')+"""</drawString>
                <drawRightString x="7cm" y="%s">[[ company.partner_id.address and company.partner_id.address[0].email or '' ]]</drawRightString>
                <lines>1.3cm %s 7cm %s</lines>
    
                <!--page bottom-->
    
                <lines>1.2cm 2.15cm 19.9cm 2.15cm</lines>
    
                <drawCentredString x="10.5cm" y="1.7cm">[[ company.rml_footer1 ]]</drawCentredString>
                <drawCentredString x="10.5cm" y="1.25cm">[[ company.rml_footer2 ]]</drawCentredString>
                <drawCentredString x="10.5cm" y="0.8cm">Contact : [[ user.name ]] - Page: <pageNumber/></drawCentredString>
            </pageGraphics>
        </pageTemplate>
    </header>"""

    _header_a4 = _header_main % ('23.0cm', '27.6cm', '27.7cm', '27.7cm', '27.8cm', '27.2cm', '26.8cm', '26.4cm', '26.0cm', '26.0cm', '25.6cm', '25.6cm', '25.5cm', '25.5cm')
    _header_letter = _header_main % ('21.3cm', '25.9cm', '26.0cm', '26.0cm', '26.1cm', '25.5cm', '25.1cm', '24.7cm', '24.3cm', '24.3cm', '23.9cm', '23.9cm', '23.8cm', '23.8cm')

    def onchange_paper_format(self, cr, uid, ids, paper_format, context=None):
        if context is None:
            context = {}
        if 'lang' not in context:
            lang = self.pool.get('res.users').browse(cr, uid, uid, context=context).context_lang
            context['lang'] = lang
        if paper_format == 'us_letter':
            return {'value': {'rml_header': self._header_letter}}
        return {'value': {'rml_header': self._header_a4}}
    
    _defaults = {
        'currency_id':
                lambda self, cr, uid, c:
                    self.pool.get('res.currency').
                        search(cr, uid, [('name', '=', 'CUP')], context=c)[0],
        'country_id':
                lambda self, cr, uid, c:
                    self.pool.get('res.country').
                        search(cr, uid, [('name', '=', 'Cuba')], context=c)[0],
                        
        'parent_id': lambda s, cr, uid, c: s.pool.get('res.company')._company_default_get(cr, uid, 'res.company', context=c),
    
    }
    
    _sql_constraints = [
        ('code_structure_uniq', 'unique(code)',
         'The code must be unique per company!'), ]
    
    

res_company()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
