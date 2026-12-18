from osv import osv, fields
import tools


class df_document_dashboard(osv.osv):

    _name = 'df.document.dashboard'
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
        tools.drop_view_if_exists(cr, 'df_document_dashboard')
        cr.execute("""
        CREATE OR REPLACE VIEW df_document_dashboard as (
        SELECT
        ir_attachment."name" AS name,
        res_users.name AS responsible,
        ir_attachment.pending_date AS pending_date,
        ir_attachment.create_date AS create_date,
        ir_attachment.write_date AS change_date,
        ir_attachment.state AS state,
        ir_attachment.id AS id
        FROM public.ir_attachment
        LEFT JOIN public.res_users ON (ir_attachment.responsible_id = \
        res_users.id)
        WHERE
        ir_attachment.state = 'inprocess'
        AND
        (ir_attachment.responsible_id = %s
        OR 
        ir_attachment.create_uid =%s))
            """,(uid,uid))
        return super(df_document_dashboard, self).search(cr, uid, args=args, offset=offset, limit=limit, order=order,
            context=context, count=count)
       
    def init(self, cr):        
        tools.drop_view_if_exists(cr, 'df_document_dashboard')
        cr.execute("""
        CREATE OR REPLACE VIEW df_document_dashboard as (
        SELECT
        ir_attachment."name" AS name,
        res_users.name AS responsible,
        ir_attachment.pending_date AS pending_date,
        ir_attachment.create_date AS create_date,
        ir_attachment.write_date AS change_date,
        ir_attachment.state AS state,
        ir_attachment.id AS id
        FROM public.ir_attachment
        LEFT JOIN public.res_users ON (ir_attachment.responsible_id = \
        res_users.id)
        WHERE
        ir_attachment.state = 'inprocess')
        """ )


df_document_dashboard()


class df_document_count_dashboard(osv.osv):

    _name = 'df.document.count.dashboard'
    _description = ''
    _auto = False

    _columns = {
            'type': fields.char('Type of document', size=256, readonly=True),
            'total': fields.integer('Count', readonly=True),
        }
    
    def search(self, cr, uid, args, offset=0, limit=None, order=None,
            context=None, count=False):
        tools.drop_view_if_exists(cr, 'df_document_dashboard')
        cr.execute("""
        CREATE OR REPLACE VIEW df_document_count_dashboard as
        (SELECT
        min(id) as id,
        count(ir_attachment.id) as total,
        (case ir_attachment.state when 'inprocess' then
        'Documentos Pendientes' else 'Documentos'  end) as type
        FROM
        public.ir_attachment
        WHERE
        (ir_attachment.responsible_id = %s
        OR 
        ir_attachment.create_uid = %s)
        GROUP BY ir_attachment.state)
        """,(uid,uid))
        return super(df_document_count_dashboard, self).search(cr, uid, args=args, offset=offset, limit=limit, order=order,
            context=context, count=count)

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'df_document_count_dashboard')
        cr.execute("""
        CREATE OR REPLACE VIEW df_document_count_dashboard as
        (SELECT
        min(id) as id,
        count(ir_attachment.id) as total,
        (case ir_attachment.state when 'inprocess' then
        'Documentos Pendientes' else 'Documentos'  end) as type
        FROM
        public.ir_attachment
        GROUP BY ir_attachment.state)
        """)


df_document_count_dashboard()
