# -*- coding: UTF-8 -*-
from osv import osv, fields
import re
from tools.translate import _


class nomenclators_base(object):
    def _check_duplication(self, cr, uid, vals, ids=[], op='create'):
        name = vals.get('name', False)
        if op == 'write':
            for support in self.browse(cr, uid, ids):
                if not name:
                    name = support.name
                res = self.search(cr, uid, [('id', '<>', support.id), ('name',
                                                                   '=', name)])
                if len(res):
                    return False
        if op == 'create':
            res = self.search(cr, uid, [('name', '=', name)])
            if len(res):
                return False
        return True
nomenclators_base()


class df_document_support(osv.osv, nomenclators_base):
    _name = "df.document.support"
    _columns = {
        'name': fields.char('Name', size=64, required=True),
    }

    def create(self, cr, uid, vals, context=None):
        if not self._check_duplication(cr, uid, vals):
            raise osv.except_osv(_('Error'), _('The name must be unique!'))
        return super(df_document_support, self).create(cr, uid, vals,
                                                       context=context)

    def write(self, cr, uid, ids, vals, context=None):
        if not self._check_duplication(cr, uid, vals, ids, op='write'):
            raise osv.except_osv(_('Error'), _('The name must be unique!'))
        return super(df_document_support, self).write(cr, uid, ids, vals,
                                                            context=context)
df_document_support()


class df_document_type(osv.osv):
    _name = "df.document.type"
    _columns = {
        'name': fields.char('Name', size=64, required=True),
        'template': fields.text('Template', size=250, required=False),
    }
df_document_type()


class df_document_channel(osv.osv):
    _name = "df.document.channel"
    _description = "Distribution Channels"
    _order = 'name'
    _columns = {
        'name': fields.char('Channel Name', size=64, required=True),
        'active': fields.boolean('Active'),
    }
    _defaults = {
        'active': lambda *a: 1,
    }
df_document_channel()

class df_document_procedence(osv.osv, nomenclators_base):
    _name = 'df.document.procedence'
    _inherits = {'res.partner.address' :'partner_address_id'}

    def name_get(self, cr, user, ids, context=None):
        if context is None:
            context = {}
        if not len(ids):
            return []
        res = []
        for r in self.read(cr, user, ids, ['name','zip','country_id', 'state_id', 'partner_id', 'street',
                                           'street2', 'street3', 'number', 'municipality_id']):
            if context.get('contact_display', 'contact')=='partner' and r['partner_id']:
                res.append((r['id'], r['partner_id'][1]))
            else:
                # make a comma-separated list with the following non-empty elements
                print r
                if r['state_id']:                    
                    state = r['state_id'][1]
                else:
                    state = False                
                if r['municipality_id']:                    
                    municipality = r['municipality_id'][1]
                else:
                    municipality = False
                if r['country_id']:                    
                    country = r['country_id'][1]
                else:
                    country = False                    
                elems = [ r['name'], r['street'], r['number'], r['street2'], r['street3'], 
                         municipality, state, country]
                addr = ', '.join(filter(bool, elems))
                if (context.get('contact_display', 'contact')=='partner_address') and r['partner_id']:
                    res.append((r['id'], "%s: %s" % (r['partner_id'][1], addr or '/')))
                else:
                    res.append((r['id'], addr or '/'))
        return res

    _columns = {
        'name': fields.char(string='Name', size=64, type="char", required="True"),
        'partner_address_id': fields.many2one('res.partner.address', ondelete='cascade'),                
        'fax': fields.char('Fax', size=64, help="Fax format\n Ex: 033-21-9999 \n Ex: 033 21 9999"),
        'email': fields.char('Email', size=64, help="E-mail format\n Ex: usuario@dominio.com"),
        'phone': fields.char('Phone', size=64, help="Phone number format\n Ex: 033-21-9999 \n Ex: 033 21 9999"),
        'procedence_type': fields.many2one('df.document.tprocedence',
                                           'Procedence Type')
    }

    def validate_email(self, cr, uid, ids):
        for procedence in self.browse(cr, uid, ids):
            if procedence.email:
                if re.match("^[a-zA-Z0-9\\-\\.\\_]+\\@(\\[?)[a-zA-Z0-9\\-\\.]+\\.([a-zA-Z]{2,3}|[0-9]{1,3\})(\\]?)$",
                    procedence.email):
                    return True
            else:
                return True
        return False

    def validate_phone(self, cr, uid, ids):
        for procedence in self.browse(cr, uid, ids):
            if procedence.phone:
                if re.match("^[0-9]{2,3}[-|.|\ ]?[0-9]{2}[-|.|\ ]?[0-9]{4}$",
                      procedence.phone):
                    return True
            else:
                return True
        return False

    def validate_fax(self, cr, uid, ids):
        for procedence in self.browse(cr, uid, ids):
            if procedence.fax:
                if re.match("^[0-9]{2,3}[-|.|\ ]?[0-9]{2}[-|.|\ ]?[0-9]{4}$",
                      procedence.fax):
                    return True
            else:
                return True
            return False
    def create(self, cr, uid, vals, context=None):
        if not self._check_duplication(cr, uid, vals):
            raise osv.except_osv(_('Error'), _('The name must be unique!'))
        return super(df_document_procedence, self).create(cr, uid, vals,
                                                       context=context)

    def write(self, cr, uid, ids, vals, context=None):
        if not self._check_duplication(cr, uid, vals, ids, op='write'):
            raise osv.except_osv(_('Error'), _('The name must be unique!'))
        return super(df_document_procedence, self).write(cr, uid, ids, vals,
                                                            context=context)

    _constraints = [
                    (validate_email, 'Error in field email', ['email'])
                    ]

df_document_procedence()


class df_document_tprocedence(osv.osv, nomenclators_base):
    _name = "df.document.tprocedence"
    _columns = {
        'name': fields.char('Name', size=64, required=True),
    }

    def create(self, cr, uid, vals, context=None):
        if not self._check_duplication(cr, uid, vals):
            raise osv.except_osv(_('Error'), _('The name must be unique!'))
        return super(df_document_tprocedence, self).create(cr, uid, vals,
                                                       context=context)

    def write(self, cr, uid, ids, vals, context=None):
        if not self._check_duplication(cr, uid, vals, ids, op='write'):
            raise osv.except_osv(_('Error'), _('The name must be unique!'))
        return super(df_document_tprocedence, self).write(cr, uid, ids, vals,
                                                            context=context)


df_document_tprocedence()

