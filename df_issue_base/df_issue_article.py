# -*- coding: utf-8 -*-
'''
Created on 29/06/2012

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

class df_issue_article(osv.osv):
    '''
    An Article contained on the Knowledge Base.
    '''
    _name = 'df.issue.article'
    _description = 'Article'
    _table_name = _name.replace('.', '_')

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
        
        field_value = field_value and field_value.strip() or ''

        if field_value:
            # Debe venir UN SOLO id en ids (i.e. NO es un arreglo)
            issue_id = int(ids)

            tags = []

            # Eliminamos los espacios sobrantes
            for tag in set(field_value.split(',')):
                tags.append(tag.strip())

            update_query = self._build_tags_update_query()

            cr.execute(update_query, (tags, issue_id))

    @staticmethod
    def text_to_tsquery(text):
        
        """ Function to parse the tags 
        @param text: the text obtained 
        @return: a parsed text.
        """
        
        words = re.split('\s+', text)
        return '|'.join(words)

    @staticmethod
    def _build_fields_sql(abstract_text, development_text):
        
        """ Function to parse the tags 
        @param abstract_text: the text from the abstract field 
        @param development_text: the text from the development field
        @return: sql code.
        """
        
        result = 'id'

        if abstract_text:
            result = result + ', ts_rank( to_tsvector( abstract), query_abstract) AS rank_abstract '

        if development_text:
            result = result + ', ts_rank( to_tsvector( development), query_development) AS rank_development '

        return result;

    @staticmethod
    def _build_from_tables_sql(abstract_text, development_text):
        
        """ Function to parse the tags 
        @param abstract_text: the text from the abstract field 
        @param development_text: the text from the development field
        @return: sql code.
        """
        
        result = 'df_issue_article'

        if abstract_text:
            ts_abstract_query = df_issue_article.text_to_tsquery(abstract_text)
            result = result + ", to_tsquery( '%s') query_abstract " % ts_abstract_query

        if development_text:
            ts_development_query = df_issue_article.text_to_tsquery(development_text)
            result = result + ", to_tsquery( '%s') query_development " % ts_development_query

        return result;

    @staticmethod
    def _build_where_sql(abstract_text, development_text, tags, ids):
        
        """ Function to parse the tags 
        @param abstract_text: the text from the abstract field 
        @param development_text: the text from the development field
        @param tags: the text from the tags field
        @param ids: List of ID
        @return: sql code.
        """
        
        result = '';

        str_ids = ','.join([str(x) for x in ids])
        result = 'id in (%s)' % str_ids

        if abstract_text or development_text or tags:
            result = result + ' AND (';

        if abstract_text:
            result = result + 'query_abstract @@ to_tsvector( abstract) '

        if development_text:
            if abstract_text:
                result = result + ' OR '

            result = result + 'query_development @@ to_tsvector( development) '

        if tags:
            if abstract_text or development_text:
                result = result + ' OR '

            result = result + " cast(ARRAY['%s'] as varchar[]) <@ _tags " % tags

        if abstract_text or development_text or tags:
            result = result + ')';

        return result

    @staticmethod
    def _build_order_by_sql(abstract_text, development_text):
        
        """ Function to create the order by section of the query
        @param abstract_text: the text from the abstract field 
        @param development_text: the text from the development field
        @return: sql code.
        """
        
        result = '';

        if abstract_text or development_text:
            if abstract_text:
                result = result + 'rank_abstract DESC'

            if development_text:
                if abstract_text:
                    result = result + ','

                result = result + 'rank_development DESC'

        return result

    @staticmethod
    def _build_sql(self,abstract_text, development_text, tags, ids, max_results):
        
        """ Function to conditionally concatenate the sections of the sql query
        @param abstract_text: the text from the abstract field 
        @param development_text: the text from the development field
        @param tags: the text from the tags field
        @param ids: List of ID
        @param max_results: the maximum amount of results to obtain from the query
        @return: sql query.
        """
        
        fields = self._build_fields_sql(abstract_text, development_text)
        from_tables = self._build_from_tables_sql(abstract_text, development_text)
        where = self._build_where_sql(abstract_text, development_text, tags, ids)
        order_by = self._build_order_by_sql(abstract_text, development_text)
        
        result = 'SELECT ' + fields + ' FROM ' + from_tables + ' WHERE ' + where

        if order_by != '':
            result = result + ' ORDER BY ' + order_by

        result = result + ' LIMIT %s' % max_results

        return result

    @staticmethod
    def find_best_matches(self,cr, abstract_text, development_text, tags, ids, max_results):
        
        """ Function to obtain best matches from articles 
        @param abstract_text: the text from the abstract field 
        @param development_text: the text from the development field
        @param tags: the text from the tags field
        @param ids: List of ID
        @param max_results: the maximum amount of results to obtain from the query
        @return: the first posible article.
        """
        
        sql = self._build_sql(self,abstract_text, development_text, tags, ids, max_results)
        cr.execute(sql)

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

        new_args = []

        for arg in args:
            if arg[0] in ["name", "category_id", "date"]:
                new_args.append(arg)
            elif arg[0] == "abstract":
                abstract_text = arg[2]
            elif arg[0] == "development":
                development_text = arg[2]
            elif arg[0] == "tags":
                tags = arg[2]

        ids = super(df_issue_article, self).search(cr, uid, new_args, offset, limit, order, context)

        if development_text or abstract_text or tags:
            ids = self.find_best_matches(self,cr, abstract_text, development_text, tags, ids, limit)

        return ids

    def convert_to_response(self, cr, uid, ids, context):
        
        """ Function to convert an article to response
        @param self: The self object of class Python
        @param cr: A database cursor
        @param uid: ID of the user currently logged in
        @param ids: List of ID
        @param context: the context used
        @return: the respose creation form with fields setted
        """
        
        article_type = context['kind']

        if article_type == 'support':
            res_model = 'df.issue.support.article'
            res_response_model = 'df.issue.support.response'
        else:
            res_model = 'df.issue.article'
            res_response_model = 'df.issue.response'

        context = {}
        user_pool = self.pool.get('res.users')
        user = user_pool.browse(cr, uid, uid, context = context)
        context['lang'] = user.context_lang

        article = self.pool.get(res_model).browse(cr, uid, ids[0], context)

        if context == None:
            context = {}

        context.update({'name': article['name']})

        return {
              'name': _('Convert to Response'),
              'view_type': 'form',
              'view_mode': 'form',
              'res_model': res_response_model,
              'type': 'ir.actions.act_window',
              'domain': [],
              'target': 'new',
              'context': context,
              'ref': 'df_response_form_view'
        }

    def create(self, cr, uid, vals, context = {}):
        vals['date'] = time.strftime('%Y-%m-%d %H:%M:%S')
        return super(df_issue_article, self).create(cr, uid, vals, context)

    _columns = {
      'name': fields.char('Title', size = 120, required = True),
      'category_id': fields.many2one('product.product', 'Category'),
      'abstract': fields.text('Abstract', required = True),
      'tags': fields.function(_tags, method = True, type = 'char',
                            string = 'Tags', fnct_inv = _tags_write,
                            size = 2000),
      'development': fields.text('Development', required = True),
      'validated': fields.boolean('Validated'),
      'date': fields.datetime('Date', readonly = True, store = True),
      'state': fields.selection(KB_ARTICLE_STATES, 'State', size = 16,
                                readonly = True,
            help = 'The state is set to \'Draft\', when a article is created.\
                \nIf the article is unvalidated the state is set to \'Open\'.\
            \nWhen the article is validated, the state is set to \'Done\'.'),
    }

    _defaults = {
      'state': 'open',
      'date': lambda *a: time.strftime('%Y-%m-%d %H:%M:%S')
    }

    _sql = """
      ALTER TABLE df_issue_article ADD COLUMN _tags varchar(32)[] DEFAULT NULL;
      CREATE INDEX df_issue_article_development_fts_idx ON df_issue_article \
      USING gin(to_tsvector('spanish', development));
      CREATE INDEX df_issue_article_abstract_fts_idx ON df_issue_article \
      USING gin(to_tsvector('spanish', abstract));
    """

df_issue_article()
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
