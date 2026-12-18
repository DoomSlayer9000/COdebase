# -*- coding: utf-8 -*-
'''
Created on 08/04/2013

@author: Desoft SSP
'''

from osv import osv, fields
from addons.crm import crm
import time
import re
from openerp.tools.translate import _

KB_ARTICLE_STATES = (
    crm.AVAILABLE_STATES[0],  # Draft
    crm.AVAILABLE_STATES[1],  # Open (unvalidated)
    crm.AVAILABLE_STATES[3],  # Closed (validated)
)

KB_ARTICLE_UNVALIDATED = 'open'
KB_ARTICLE_VALIDATED = 'done'

class df_issue_support_article(osv.osv):
    '''
    An Article contained on the Knowledge Base.
    '''
    _name = 'df.issue.support.article'
    _description = 'Article Suppport'
    _table_name = _name.replace('.', '_')

    def _auto_init(self, cr, context=None):
        super(df_issue_support_article, self)._auto_init(cr, context)
        # Use unique index to implement unique constraint on the lowercase name (not possible using a constraint)
        cr.execute("SELECT indexname FROM pg_indexes WHERE indexname = 'issue_support_article_uniq'")
        if not cr.fetchone():
            cr.execute('CREATE UNIQUE INDEX "issue_support_article_uniq" ON df_issue_support_article (upper(ref))')

    def _build_tags_select_query(self, ids):
        
        """ Function to create the select query used to get articles based on tags
        @param self: The self object of class Python
        @param ids: List of ID
        @return: Return SQL code of the query.
        """
        
        if len(ids) == 1:
            result = """
                SELECT id, _tags
                FROM """ + self._table_name + """
                WHERE id = %s;
                """
        else:
            result = """
                SELECT id, _tags
                FROM """ + self._table_name + """
                WHERE id IN %s;
                """

        return result

    def _build_tags_update_query(self):
        
        """ Function to create the update query used to get articles based on tags
        @param self: The self object of class Python
        @return: Return SQL code of the query.
        """
        
        result = 'UPDATE ' + self._table_name + ' SET _tags = %s WHERE id = %s;'

        return result

    def _tags(self, cr, uid, ids, field_name, arg, context):
        
        """ Function to get the work team category that was defined in configuration
        @param self: The self object of class Python
        @param cr: A database cursor
        @param uid: ID of the user currently logged in
        @param ids: List of ID
        @param field_name: field_name
        @param arg: creation date of incident
        @param context: the context used
        @return: Return a list of tags.
        """
        
        query = self._build_tags_select_query(ids)

        cr.execute(query, (tuple(ids),))
        issues = cr.fetchall()

        result = {}

        for issue in issues:
            if issue[1] is not None:
                result[issue[0]] = ','.join(issue[1])

        return result

    def _tags_write(self, cr, uid, ids, field_name, field_value, arg, context):
        
        """ Function to write the tags on an article
        @param self: The self object of class Python
        @param cr: A database cursor
        @param uid: ID of the user currently logged in
        @param ids: List of ID
        @param field_name: field_name
        @param field_value: field_value
        @param arg: creation date of incident
        @param context: the context used
        
        """
        issue_id = int(ids)

        tags = []
        field_value = field_value and field_value.strip() or ''

        if field_value:
            # Eliminamos los espacios sobrantes de los tags
            for tag in set(field_value.split(',')):
                tags.append(tag.strip())

        update_query = self._build_tags_update_query()
        cr.execute(update_query, (tags, issue_id))

    def _article_exists(self, cr, uid, name):
        items = self.search(cr, uid, [('name', '=', name)])
        return (len(items) > 0)

    def _check_unique(self, cr, uid, vals):
        
        """ Constraint Function to check the name uniqness on an article
        @param self: The self object of class Python
        @param cr: A database cursor
        @param uid: ID of the user currently logged in
        @param ids: List of ID
        @param vals: values involved
               
        """
        
        if 'name' in vals and self._article_exists(cr, uid, vals['name']):
            raise osv.except_osv(_('Error ! '), _('An article with the same title already exists.'))

    @staticmethod
    def text_to_tsquery(text):
        
         
        """ Function to parse the tags 
        @param text: the text obtained 
        @return: a parsed text.
        """
        
        words = re.split('\s+', text)
        return '|'.join(words)

    @staticmethod
    def find_best_matches(cr, abstract_text, development_text, tags, ids, max_results):
        
        """ Function to obtain best matches from articles 
        @param abstract_text: the text from the abstract field 
        @param development_text: the text from the development field
        @param tags: the text from the tags field
        @param ids: List of ID
        @param max_results: the maximum amount of results to obtain from the query
        @return: the first posible article.
        """
        
        table_name = 'df_issue_support_article'

        query = 'SELECT id'

        if abstract_text:
            query = query + ', ts_rank( to_tsvector( abstract), query_abstract) AS rank_abstract '

        if development_text:
            query = query + ', ts_rank( to_tsvector( development), query_development) AS rank_development '

        query = query + ' FROM ' + table_name

        if abstract_text:
            ts_abstract_query = df_issue_support_article.text_to_tsquery(abstract_text)
            query = query + ", to_tsquery( '%s') query_abstract " % ts_abstract_query

        if development_text:
            ts_development_query = df_issue_support_article.text_to_tsquery(development_text)
            query = query + ", to_tsquery( '%s') query_development " % ts_development_query

        query = query + ' where '

        if abstract_text:
            query = query + 'query_abstract @@ to_tsvector( abstract) '

        if development_text:
            if abstract_text:
                query = query + ' and '

            query = query + 'query_development @@ to_tsvector( development) '

        if tags:
            if abstract_text or development_text:
                query = query + ' and '
            query = query + " '{%s}' <@ cast(upper(cast(_tags as varchar)) AS character varying(32)[]) " % tags

        str_ids = ','.join([str(x) for x in ids])
        query = query + ' and id in (%s)' % str_ids

        if abstract_text or development_text:
            query = query + ' order by '

            if abstract_text:
                query = query + 'rank_abstract DESC'

            if development_text:
                if abstract_text:
                    query = query + ','
                query = query + 'rank_development DESC'

        query = query + ' limit %s' % max_results

        cr.execute(query)
        articles = cr.fetchall()
        result = [x[0] for x in articles]

        return result

    def default_get(self, cr, uid, fields, context = None):
        
        """ Function to get an article
        @param self: The self object of class Python
        @param cr: A database cursor
        @param uid: ID of the user currently logged in
        @param ids: List of ID
        @param fields: fields to obtain
        @param context: the context used
        
        """
        
        result = {}

        for field in fields:
            value = ''

            if context != None:
                if field in context:
                    value = context[field]

            result[field] = value

        return result

    def search(self, cr, uid, args, offset = 0, limit = 2000, order = None, context = None, count = False):
        
        """ Function to get an article
        @param self: The self object of class Python
        @param cr: A database cursor
        @param uid: ID of the user currently logged in
        @param args: List of arguments
        @param offset: the offset clause 
        @param limit: the limit of records to obtain
        @param order: order clause to use 
        @param context: the context used
        @param count: the record count
        """
        abstract_text = None
        development_text = None
        tags = None

        for arg in args:
            if arg[0] == "abstract":
                abstract_text = arg[2]
            elif arg[0] == "development":
                development_text = arg[2]
            elif arg[0] == "tags":
                tags = arg[2]
                tags = tags.upper()
        limite=2000
        ids = super(df_issue_support_article, self).search(cr, uid, args, offset, limite, order, context)

        if development_text or abstract_text or tags:
            ids = self.find_best_matches(cr, abstract_text, development_text, tags, ids, limite)

        return ids

    def convert_to_response(self, cr, uid, ids, context = {}):
        
        """ Function to convert an article to response
        @param self: The self object of class Python
        @param cr: A database cursor
        @param uid: ID of the user currently logged in
        @param ids: List of ID
        @param context: the context used
        @return: the respose creation form with fields setted
        """
        
        user_pool = self.pool.get('res.users')
        user = user_pool.browse(cr, uid, uid, context = context)
        context['lang'] = user.context_lang

        article = self.pool.get('df.issue.support.article').browse(cr, uid, ids[0], context)

        if context == None:
            context = {}

        context.update({'name': article['name']})

        return {
              'name': _('Convert to Response'),
              'view_type': 'form',
              'view_mode': 'form',
              'res_model': 'df.issue.support.response',
              'type': 'ir.actions.act_window',
              'domain': [],
              'target': 'new',
              'context': context,
              'ref': 'df_response_form_view'
        }

    def _ensure_state(self, vals):
        if 'validated' in vals:
            if vals['validated']:
                vals['state'] = KB_ARTICLE_VALIDATED
            else:
                vals['state'] = KB_ARTICLE_UNVALIDATED

    def create(self, cr, uid, vals, context = {}):
        self._check_unique(cr, uid, vals)
        vals['date'] = time.strftime('%Y-%m-%d %H:%M:%S')
        self._ensure_state(vals);
        
        date = time.strftime('%Y-%m-%d').split('-')
        code = 'df_issue_support_article-' + str(date[0])
        sequence_name = code
        prefix = 'ART-'
        suffix = '-' + str(date[0])
        sequence_type_ids = self.pool.get('ir.sequence.type').search(cr, uid,
                                                     [('code', '=', code)])
        if not sequence_type_ids:
            self.pool.get('ir.sequence.type').create(cr, uid,
                                         {'name':sequence_name , 'code':code})
        
        sequence_ids = self.pool.get('ir.sequence').search(cr, uid,
                         [('code', '=', code), ('name', '=', sequence_name) ])
        if not sequence_ids:
            self.pool.get('ir.sequence').create(cr, uid,
                         {'name':sequence_name, 'code':code, 'suffix' :suffix, 'prefix' :prefix})

        number = self.pool.get('ir.sequence').get(cr, uid, code)
        vals['ref'] = number

        return super(df_issue_support_article, self).create(cr, uid, vals, context)

    def write(self, cr, uid, ids, vals, context = {}):
        self._check_unique(cr, uid, vals)
        self._ensure_state(vals);
        record = self.browse(cr, uid, ids)[0]
        if not record.ref or record.ref == None:
            date = time.strftime('%Y-%m-%d').split('-')
            code = 'df_issue_support_article-' + str(date[0])
            sequence_name = code
            seq_id = self.pool.get('ir.sequence').search(cr, uid,
                                             [('name', '=', sequence_name)])[0]
            seq_number = self.pool.get('ir.sequence').get_id(cr, uid,
                                                              seq_id, 'id=%s')
            vals['ref'] = seq_number
        return super(df_issue_support_article, self).write(cr, uid, ids, vals, context)

    _columns = {
      'ref': fields.char('Reference', size=128, readonly = True,
                store = True),
      'name': fields.char('Title', size = 120, required = True),
      'category_id': fields.many2one('product.product', 'Category'),
      'abstract': fields.text('Abstract', required = True),
      'tags': fields.function(_tags, method = True, type = 'char',
                            string = 'Tags', fnct_inv = _tags_write,
                            size = 2000, required = True),
      'development': fields.text('Development', required = True),
      'validated': fields.boolean('Validated'),
      'date': fields.datetime('Date', readonly = True, store = True),
      'state': fields.selection(KB_ARTICLE_STATES, 'State', size = 16,
                                readonly = True,
            help = 'The state is set to \'Open\' when created.\
            \nIf the article is unvalidated the state is set to \'Open\'.\
            \nWhen the article is validated, the state is set to \'Done\'.'),
    }

    _defaults = {
      'state': 'open',
      'date': lambda *a: time.strftime('%Y-%m-%d %H:%M:%S')
    }

    _sql = """
      ALTER TABLE df_issue_support_article ADD COLUMN _tags varchar(32)[] DEFAULT NULL;
      CREATE INDEX df_issue_support_article_development_fts_idx ON df_issue_support_article \
      USING gin(to_tsvector('spanish', development));
      CREATE INDEX df_issue_support_article_abstract_fts_idx ON df_issue_support_article \
      USING gin(to_tsvector('spanish', abstract));
    """

df_issue_support_article()
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
