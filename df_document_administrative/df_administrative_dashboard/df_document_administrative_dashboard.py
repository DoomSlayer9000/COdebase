from osv import osv, fields
import tools


class df_document_administrative_dashboard(osv.osv):

    _name = 'df.document.administrative.dashboard'
    _description = ''
    _auto = False

    _columns = {
            'name': fields.char('Name', size=256, readonly=True),
            'responsible': fields.char('Responsible', size=256, readonly=True),
            'pending_date': fields.date('Pending Date', readonly=True),
            'state': fields.selection([('created', 'Created'),
                                   ('inprocess', 'In Process'),
                                   ('processed', 'Processed'),
                                   ('supervised', 'Supervised')
                                   ],
                                  'State', readonly=True),
        }
    
    def search(self, cr, uid, args, offset=0, limit=None, order=None,
            context=None, count=False):
        tools.drop_view_if_exists(cr, 'df_document_administrative_dashboard')
        cr.execute("""
        CREATE OR REPLACE VIEW df_document_administrative_dashboard as (
        SELECT
        df_document_administrative."name" AS name,
        res_users.name AS responsible,
        df_document_administrative.pending_date AS pending_date,
        df_document_administrative.state AS state,
        df_document_administrative.id AS id
        FROM df_document_administrative
        LEFT JOIN public.res_users ON (df_document_administrative.responsible_id = \
        res_users.id)
        WHERE
        df_document_administrative.state = 'inprocess'
        AND
        (df_document_administrative.responsible_id = %s
        OR 
        df_document_administrative.create_uid =%s)
        )
        """,(uid,uid))
        return super(df_document_administrative_dashboard, self).search(cr, uid, args=args, offset=offset, limit=limit, order=order,
            context=context, count=count)

    def init(self, cr):
        tools.drop_view_if_exists(cr,
                                      'df_document_administrative_dashboard')
        cr.execute("""
        CREATE OR REPLACE VIEW df_document_administrative_dashboard as (
        SELECT
        df_document_administrative."name" AS name,
        res_users.name AS responsible,
        df_document_administrative.pending_date AS pending_date,
        df_document_administrative.state AS state,
        df_document_administrative.id AS id
        FROM df_document_administrative
        LEFT JOIN public.res_users ON (df_document_administrative.responsible_id = \
        res_users.id)
        WHERE
        df_document_administrative.state = 'inprocess'
        )
        """)
            
df_document_administrative_dashboard()


class df_document_administrative_count_dashboard(osv.osv):

    _name = 'df.document.administrative.count.dashboard'
    _description = ''
    _auto = False

    _columns = {
            'doc_type': fields.char('Type of document', size=256, readonly=True),
            'total': fields.integer('Count', readonly=True),
        }

    def init(self, cr):
        tools.drop_view_if_exists(cr,
                                  'df_document_administrative_count_dashboard')
        cr.execute("""
        CREATE OR REPLACE VIEW df_document_administrative_count_dashboard as
        (SELECT
        min(id) as id,
        count(df_document_administrative.id) as total,
        (case df_document_administrative.state when 'inprocess' then\
        'Documentos Administrativos Pendientes' else \
        'Documentos Administrativos' end) as doc_type
        FROM
        public.df_document_administrative
        GROUP BY doc_type
        )
        """)


df_document_administrative_count_dashboard()
