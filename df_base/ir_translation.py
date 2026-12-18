# -*- encoding: utf-8 -*-
""" Created on May 10, 2014
Refactorization of df_translation.py

@autor: peterjunior
"""
import tools
from osv import osv


class ir_translation(osv.osv):
    ''' This is an extension to allow the search for a similar translation when
    the original one not found

    Created on May 16, 2013

    @author: aek
    '''
    _inherit = 'ir.translation'

    @tools.ormcache(skiparg=3)
    def _get_source(self, cr, uid, name, types, lang, source=None):
        """
        Returns the translation for the given combination of name, type,
        language and source. All values passed to this method should be unicode
        (not byte strings), especially ``source``.

        :param name: identification of the term to translate, such as field name
                     (optional if source is passed)
        :param types: single string defining type of term to translate
                      (see ``type`` field on ir.translation), or sequence of
                      allowed types (strings)
        :param lang: language code of the desired translation
        :param source: optional source term to translate (should be unicode)
        :rtype: unicode
        :return: the request translation, or an empty unicode string if no
                 translation was found and `source` was not passed
        """
        if not lang:
            return u''
        if isinstance(types, basestring):
            types = (types,)
        if source:
            query = """SELECT value
                       FROM ir_translation
                       WHERE lang=%s
                        AND type in %s
                        AND src=%s"""
            params = (lang or '', types, tools.ustr(source))
            if name:
                query += " AND name=%s"
                params += (tools.ustr(name),)
            cr.execute(query, params)
        else:
            cr.execute("""SELECT value
                          FROM ir_translation
                          WHERE lang=%s
                           AND type in %s
                           AND name=%s""",
                    (lang or '', types, tools.ustr(name)))
        res = cr.fetchone()
        trad = res and res[0] or u''
        # try to obtain the translation by other means
        if source and not trad:
            cr.execute("""SELECT value
                          FROM ir_translation
                          WHERE lang=%s
                           AND lower(src)=lower(%s)""",
                    (lang or '', tools.ustr(source)))
            res = cr.fetchone()
            trad = res and res[0] or u''
            if source and not trad:
                trad = tools.ustr(source)
        return trad

    @tools.ormcache_multi(skiparg=3, multi=6)
    def _get_ids(self, cr, uid, name, tt, lang, ids):
        translations = dict.fromkeys(ids, False)
        if ids:
            cr.execute('select res_id,value ' \
                         'from ir_translation ' \
                        'where lang=%s ' \
                          'and type=%s ' \
                          'and name=%s ' \
                          'and res_id IN %s',
                      (lang, tt, name, tuple(ids)))
            for res_id, value in cr.fetchall():
                translations[res_id] = value
            # try to obtain the translation by other means
            res_model, res_field = name.split(',')
            res_table = self.pool.get(res_model)._table
            for (res_id, value) in filter(lambda (idx, v): not v,
                                          translations.iteritems()):
                cr.execute('select %s from %s where id=%%s' % (res_field, res_table), (res_id,))
                res = cr.fetchone()
                src = tools.ustr(res and res[0] or u'')
                cr.execute('select value ' \
                             'from ir_translation ' \
                            'where lang=%s ' \
                              'and lower(src) = lower(%s)',
                          (lang or '', src))
                res = cr.fetchone()
                translations[res_id] = res and res[0] or src
        return translations

ir_translation()
