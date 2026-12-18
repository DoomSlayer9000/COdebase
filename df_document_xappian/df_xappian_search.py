'''
Created on 14/09/2012

@author: tony
'''
import xapian
import datetime
import re
import os
from tools import config


class TextMachine(object):
    """
    Simplified formatting class for extracting and highlighting parts of
    a document that match a search query.
    """

    def __init__(self, extractLength=None, highlightTemplate=None
                 , joinText=' ... '):
        self.extractLength = extractLength
        self.highlightTemplate = highlightTemplate
        self.joinText = joinText

    def process(self, queryString, content):
        # Parse query
        queryParser = xapian.QueryParser()
        queryParser.set_stemmer(xapian.Stem('english'))
        queryParser.set_stemming_strategy(xapian.QueryParser.STEM_SOME)
        query = queryParser.parse_query(queryString, xapian.QueryParser.FLAG_PARTIAL|xapian.QueryParser.FLAG_WILDCARD)
        # Parse content after replacing non-alphanumeric characters with spaces
        queryParser.parse_query(re.sub('\W', ' ', content).lower())
        # Create search pattern
        documentTerms = sum([list(queryParser.unstemlist(x)) for x in set(query)], [])
        if not documentTerms:
            documentTerms = set(query)
        pattern = re.compile(r'\b(%s)\b' % '|'.join(re.escape(x) for x in documentTerms), re.IGNORECASE)
        # If the user does not want to extract text or there is no queryString,
        if not self.extractLength or not queryString:
            extract = content
        # If the user wants to extract text and there is a queryString,
        else:
            # Initialize
            extractIntervals = []
            extractLengthHalved = self.extractLength / 2
            # For each matchInterval,
            for match in pattern.finditer(content):
                # Prepare
                mStart = max(0, match.start() - extractLengthHalved)
                mEnd = min(len(content), match.end() + extractLengthHalved)
                # Absorb it
                absorbInterval((mStart, mEnd), extractIntervals)
            # Load extracts
            extract = self.joinText.join(content[eStart:eEnd].strip() for eStart, eEnd in extractIntervals)
        # If the user wants to highlight relevant terms and there is a queryString,
        if self.highlightTemplate and queryString:
            extract = pattern.sub(self.highlightTemplate % r'\1', extract)
        # Return
        return extract


def absorbInterval((mStart, mEnd), extractIntervals):
    'Merge overlapping intervals'
    # For each extractInterval,
    for eIndex, (eStart, eEnd) in enumerate(extractIntervals):
        # If the matchInterval is contained in an existing extractInterval,
        if eStart <= mStart and eEnd >= mEnd:
            # Ignore it because we have it already
            return
        # If the matchInterval overlaps the left side of extractInterval,
        elif mEnd > eStart and mEnd < eEnd:
            # Extend the extractInterval in that direction
            extractIntervals[eIndex] = mStart, eEnd
            return
        # If the matchInterval overlaps the right side of extractInterval,
        elif mStart > eStart and mStart < eEnd:
            # Extend the extractInterval in that direction
            extractIntervals[eIndex] = eStart, mEnd
            return
    # The matchInterval does not overlap any existing extractInterval
    extractIntervals.append((mStart, mEnd))


class df_xappian_search(object):
    '''
    Class to index document 
    '''
    def __init__(self, match_rank, match_docid, documentOwnerID, date
                 , content, url):
        '''
        Constructor
        '''
        self.match_rank = match_rank
        self.match_docid = match_docid
        self.documentOwnerID = documentOwnerID
        self.documentOwnerID = documentOwnerID
        self.date = date
        self.content = content
        self.url = url

    def get_url(self):
        return self.__url

    def set_url(self, value):
        self.__url = value

    def del_url(self):
        del self.__url

    def get_match_rank(self):
        return self.__match_rank

    def get_match_docid(self):
        return self.__match_docid

    def get_document_owner_id(self):
        return self.__documentOwnerID

    def get_date(self):
        return self.__date

    def get_content(self):
        return self.__content

    def set_match_rank(self, value):
        self.__match_rank = value

    def set_match_docid(self, value):
        self.__match_docid = value

    def set_document_owner_id(self, value):
        self.__documentOwnerID = value

    def set_date(self, value):
        self.__date = value

    def set_content(self, value):
        self.__content = value

    def del_match_rank(self):
        del self.__match_rank

    def del_match_docid(self):
        del self.__match_docid

    def del_document_owner_id(self):
        del self.__documentOwnerID

    def del_date(self):
        del self.__date

    def del_content(self):
        del self.__content

    match_rank = property(get_match_rank, set_match_rank, del_match_rank, "match_rank's docstring")
    match_docid = property(get_match_docid, set_match_docid, del_match_docid, "match_docid's docstring")
    documentOwnerID = property(get_document_owner_id, set_document_owner_id, del_document_owner_id, "documentOwnerID's docstring")
    date = property(get_date, set_date, del_date, "date's docstring")
    content = property(get_content, set_content, del_content, "content's docstring")
    url = property(get_url, set_url, del_url, "url's docstring")

    def _to_xml(self):
        return '<document><fields><field name ="%s">%s</field><field name ="%s">%s</field><field name ="%s">%s</field><field name ="%s">%s</field><field name ="%s"><![CDATA[%s]]></field><field name ="%s">%s</field></fields></document>' % ('match_rank' , self.match_rank, 'match_docid', self.match_docid, 'documentOwnerID', self.documentOwnerID, 'date', self.date, 'content', self.content, 'url', self.url)

    @staticmethod
    def search(queryString, offset=0, limit=None, byDate=False, ownerID=None, extractLength=100):
        databasePath = os.path.abspath(os.path.join(config.get_misc('xappian', 'path_db'), config.get_misc('xappian', 'name_db')))
        database = xapian.WritableDatabase(databasePath, xapian.DB_OPEN)
        # Set slot constants
        xapian_file_name, xapian_when, xapian_owner_id = xrange(3)

        queryParser = xapian.QueryParser()
        queryParser.set_stemmer(xapian.Stem('english'))
        queryParser.set_database(database)
        queryParser.set_stemming_strategy(xapian.QueryParser.STEM_SOME)
        query = queryParser.parse_query(queryString, xapian.QueryParser.FLAG_PARTIAL|xapian.QueryParser.FLAG_WILDCARD)
        # Set offset and limit for pagination
        limit = limit or database.get_doccount()
        # Start query session
        enquire = xapian.Enquire(database)
        enquire.set_query(query)
        # Sort by date
        if byDate:
            enquire.set_sort_by_value(xapian_when)
        if ownerID == None:
            matches = enquire.get_mset(offset, limit)
        else:
            # Filter by ownerID
            matches = enquire.get_mset(offset, limit, None, xapian.MatchDecider(ownerID))
        # Display matches
        xml = '<data>'
        lista = []
        for match in matches:
            # Load
            documentWhen = match.document.get_value(xapian_when)
            #documentOwnerID = int(xapian.sortable_unserialise(match.document.get_value(xapian_owner_id)))
            # Display
            #print '==================='
            #print 'rank=%s, documentID=%s, ownerID=%s, date=%s' % (match.rank, match.docid, documentOwnerID, datetime.datetime.strptime('2011/05/19:22:12:39', '%Y/%m/%d:%H:%M:%S').strftime('%m/%d/%Y'))
            #print 'rank=%s, documentID=%s' % (match.rank, match.docid)
            # Process
            content = match.document.get_data()
            cont = content.split('\n')
            dicc={}
            for value in cont:
                spl = value.split('=', 1)
                dicc[spl[0]] = spl[1]

            extract = TextMachine(extractLength, '[%s]').process(queryString, dicc['sample'])
            fname = dicc['url'].split('/', 1)
            lista.append(fname[1]) 

            #print '==================='
            #print 'Number of documents matching query: %s' % matches.get_matches_estimated()
            #print 'Number of documents returned: %s' % matches.size()
            #xml = xml + (df_xappian_search(match.rank, match.docid, documentOwnerID, datetime.datetime.strptime('2011/05/19:22:12:39', '%Y/%m/%d:%H:%M:%S').strftime('%m/%d/%Y'), extract, dicc['url']))._to_xml()
            #print lista_document
        xml = xml + '</data>'
        #print matches.get_matches_lower_bound() 
        return lista



        