# -*- coding: utf-8 -*-

from osv import osv, fields
from tools.translate import _


class df_other_value(osv.osv):
    _name = 'df.other.value'
    _description = 'Other Value'
    _rec_name = 'description'

    _columns = {
        'company_id':
            fields.many2one('res.company', 'Company', required=True,
                            help='Company'),
        'description':
            fields.char('Description', size=64, required=True,
                        help='Other value description'),
    }

    def _auto_init(self, cr, context=None):
        super(df_other_value, self)._auto_init(cr, context)
        # Use unique index to implement unique constraint on the lowercase name (not possible using a constraint)
        cr.execute("SELECT indexname FROM pg_indexes WHERE indexname = 'df_other_value_description_model_uid_unique_index'")
        if not cr.fetchone():
            cr.execute('CREATE UNIQUE INDEX "df_other_value_description_model_uid_unique_index" ON df_other_value (lower(description),company_id)')

    _defaults = {
        'company_id':
            lambda s, cr, uid,
                c={}: s.pool.get('res.company')._company_default_get(cr, uid,
                                                            'df.other.value',
                                                                    context=c),
    }

    _sql_constraints = [
        ('desc_unique', 'unique (description,company_id)',
            'Already exists that description !!'),
    ]

    def _check_description(self, cr, uid, ids, context=None):
        """
        return true or false if already exists a other value
         with the given description
        """
        obj = self.browse(cr, uid, ids[0], context=context)
        return not self.search_count(cr, uid, [('description', 'ilike', \
                                               obj.description),
                                               ('id', '!=', obj.id)])

    _constraints = [
        (_check_description,
            'The Other Value Description already exists!', ['description']),
    ]

    def unlink(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        pool_other_value_details = self.pool.get('df.other.value.details')
        for id_ in ids:
            other_value_ids = pool_other_value_details.search(cr,
                                           uid, [('other_value_id', '=', id_)],
                                           context=context)
            if len(other_value_ids) != 0:
                raise osv.except_osv(_("Warning"),
                                 _("You can not delete this other value "
                                   "because it is associated with a detail "
                                   "line of a cash count"))
        return super(df_other_value, self).\
                                        unlink(cr, uid, ids, context=context)

df_other_value()
