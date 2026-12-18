
class graph():
    
    def __init__(self, data):
        
        self.data = data
        
    def request (self,column_offset,rows_offset,type):
        
        if(type != "pie"):
           return self.bar(column_offset, rows_offset)
        else:
           return self.pie(column_offset, rows_offset)
    
    def pie(self,column_offset,rows_offset):
        
        """
        This method is used to retrive correct values for pie charts.
        """
        graph = {}
        #getting rows without last row and last column of each row
        data_table = [[r['value'] for r in row] for row in self.data[column_offset:-1]]
        cross_table = []
        for row in data_table:
            tmp = []
            first_part = row[:rows_offset]
            second_part_tmp = row[-1:]
            second_part = []
            try:
                second_part.append(float(second_part_tmp[0]))
            except:
                raise Exception('Wrong data to make a pie, use measures that have same agregation.')
            tmp.append("/".join(first_part))
            tmp.extend(second_part)
            cross_table.append(tmp)
        metadata_real = [
         {
            "colIndex":0,
            "colType":"String",
            "colName":"Categories"
          },{
            "colIndex":1,
            "colType":"Numeric",
            "colName":"Value"
          }]
        
        graph["resultset"] = cross_table
        graph["metadata"] = metadata_real
        return graph
 
    def bar(self,column_offset,rows_offset):
        """
        This method is used to retrive correct values for bar and line charts.
        """
        graph = {}
        #getting rows without last row and last column of each row
        data_table = [[r['value'] for r in row[:-1]] for row in self.data[column_offset:-1]]
        cross_table = []
        max_length = 0
        for row in data_table:
            tmp = []
            first_part = row[:rows_offset]
            second_part = row[rows_offset:]
            tmp.append("/".join(first_part))
            if(len(tmp[0]) > max_length):
                max_length = len(tmp[0])
            tmp.extend(second_part)
            cross_table.append(tmp)
        metadata = self.data[:column_offset]
        metadata_real = []
        metadata_u = []
        for i in range(rows_offset):
            metadata_u.append(metadata[0][i]['value'])
        metadata_real.append("/".join(metadata_u))
        for i in range(rows_offset,len(metadata[0])-1):
            tmp = {"colIndex":i,
                   "colType":"Numeric"}
            colname = []
            for m in metadata:
                colname.append(m[i]['value'])
            tmp["colName"] = '/'.join(colname)
            metadata_real.append(tmp)
        
        graph["resultset"] = cross_table
        graph["metadata"] = metadata_real
        graph["max_length"] = max_length
        return graph

#    def bar(self,column_offset,rows_offset):
#        """
#        This method is used to retrive correct values for bar and line charts.
#        """
#        graph = {}
#        #getting rows without last row and last column of each row
#        data_table = [[r['value'] for r in row[:-1]] for row in self.data[column_offset:-1]]
#        cross_table = []
#        ticks = []
#        for row in data_table:
#            tmp = []
#            first_part = row[:rows_offset]
#            second_part = [ float(r) for r in row[rows_offset:]]
#            ticks.append("/".join(first_part))
#            cross_table.append(second_part)
##        metadata = self.data[:column_offset]
##        metadata_real = []
##        metadata_u = []
##        for i in range(rows_offset):
##            metadata_u.append(metadata[0][i]['value'])
##        metadata_real.append("/".join(metadata_u))
##        for i in range(rows_offset,len(metadata[0])-1):
##            tmp = {"colIndex":i,
##                   "colType":"Numeric"}
##            colname = []
##            for m in metadata:
##                colname.append(m[i]['value'])
##            tmp["colName"] = '/'.join(colname)
##            metadata_real.append(tmp)
##        
#        graph["resultset"] = cross_table
#        graph["ticks"] = ticks
#        return graph
        
 