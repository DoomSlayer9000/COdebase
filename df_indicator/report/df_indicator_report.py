# -*- coding: utf-8 -*-

import time
from report import report_sxw
from tools.translate import _
from df_indicator.df_constant import INDICATOR_TYPE


class df_indicator_report(report_sxw.rml_parse):

    """Custom parser for Indicator report."""

    def _get_desc_indicator_type(self, indicator_type, context=None):
        """
        Get and translate description of indicator type.

        Indicator type come from a list of tuples with the following structure:
        [(key,value),...]

        :param indicator_type: key of indicator type.
        :type indicator_type: string

        :return: Translation of value that represent the indicator type.
        :rtype: string

        """

        if context is None:
            context = {}
        for t in INDICATOR_TYPE:
            if t[0] == indicator_type:
                des = t[1]
                return _(des)

    def __init__(self, cr, uid, name, context):
        """Constructor of custom parser."""

        super(df_indicator_report, self).__init__(cr, uid, name, context)
        self.localcontext.update({
            'time': time,
            '_get_desc_indicator_type': self._get_desc_indicator_type,
            'lang': context.get('lang'),
            'context': context
        })


report_sxw.report_sxw('report.df.indicator.report', 'df.indicator',
                       'addons/df_indicator/report/df_indicator_report.rml', \
                       parser=df_indicator_report)
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
