from osv import osv, fields


class df_dynamic_model(osv.osv):

    _name = 'df.dynamic.model'
    _description = ''

    _columns = {
        'name': fields.char('Name', required=True, size=256),
        'view_id': fields.integer('View', size=64),

        }

    def create(self, cr, uid, vals, context=None):
        template = super(df_dynamic_model, self).create(cr, uid, vals,
                                                       context=context)
        return template

df_dynamic_model()
