
import cubes
import sqlalchemy
from cache_engine import Cache
import hashlib

class engine():
            
    
    def __init__(self,model):
        
        self.cube_name = model['cube_name']
        self.schema_name = model['schema_name']
        self.model = cubes.create_model(model)
        engine = sqlalchemy.create_engine(model['connection_url']) 
        #This is a way to load the model from file
        #model = cubes.load_model("/openerp/addons/ERP/df_bi/df_olap_engine/model.json")
        
        self.cube = self.model.cube(self.cube_name)
        #Create_workspace allow this parameters dimension_prefix='dim_',dimension_schema='comun'
        workspace = cubes.create_workspace("sql", self.model, engine=engine,schema=model['db_schema'],simplify_dimension_references=False)
        self.browser = workspace.browser(self.cube)
    
    def members(self,level_name,hierarchy_name,dimension_name):
        
        self.model.dimension(dimension_name).hierarchies[hierarchy_name].levels
        dimension =  self.model.dimension(dimension_name)
        hierarchy = dimension.hierarchy(hierarchy_name)
        label_attribute = dimension.level(level_name).label_attribute
        depth = hierarchy.level_index(level_name)+1
        
        #cell = self.browser.full_cube()
        cell = cubes.Cell(self.cube)
        
        result = self.browser.values(cell,dimension=dimension_name,depth = depth,hierarchy=hierarchy_name)
        tmp_obj = {}
        tmp_obj['dimension'] = dimension_name
        tmp_obj['hierarchy'] = hierarchy_name
        tmp_obj['level'] = level_name
        tmp_obj['label_attribute'] = label_attribute.name
        names = []
        unique_names = []
        for value in result:
            name, uniquename = self.get_unique_name(tmp_obj, value, self.model) 
            names.append(name)
            unique_names.append(uniquename)
        return names,unique_names
    
    
    def request(self,rows,columns,filters,measures):
        
        self.rows = [r for r in rows]
        self.columns = [c for c in columns]
        self.filters = filters
        self.measures = [m for m in measures]
        
        rows = []
        columns = []
        
        #cell = self.browser.full_cube()
        cell = cubes.Cell(self.cube)
        
        if(self.filters):
            cell = self.apply_filters_to_cell(cell,self.filters)
        
        
        #Build the string_cache by join all rows columns and measures
        #Filters are included coercing cell cuts
        string_chache = 'S_'
        string_chache += '_'.join([self.schema_name])
        string_chache += '_C_'
        string_chache += '_'.join([self.cube_name])
        string_chache += '_R_'
        string_chache += '_'.join(self.rows)
        string_chache += '_Col_'
        string_chache += '_'.join(self.columns)
        string_chache += '_M_'
        string_chache += '_'.join(self.measures)
        string_chache += '_F_'
        string_chache += '_'+ cell.to_str()
        md5 = hashlib.md5()
        md5.update(string_chache)
        string_chache = md5.hexdigest()
        cache = Cache()
        if(cache.aviable):
            retrieved = cache.get(string_chache)
            if(retrieved):
                return retrieved
        
        drill_down_list=[]
        drill_down_list_rows = []
        for row in self.rows:
            
            tmp_obj = {}
            temp = str(row).split('.')
            dim_index = self.dim_index(drill_down_list, temp[0])
            if(dim_index != None and self.model.dimension(temp[0]).hierarchy(temp[1]) \
                == self.model.dimension(drill_down_list[dim_index][0]).hierarchy(drill_down_list[dim_index][1])):
                
                self.model.dimension(temp[0]).hierarchies[temp[1]].levels
                index_1 = self.model.dimension(temp[0]).hierarchy(temp[1]).level_index(temp[2])
                index_2 = self.model.dimension(drill_down_list[dim_index][0]).hierarchy(drill_down_list[dim_index][1]).level_index(drill_down_list[dim_index][2])
                if( index_1 > index_2):
                    del drill_down_list[dim_index]
                    drill_down_list.append((temp[0],temp[1],temp[2]))
            else:
                drill_down_list.append((temp[0],temp[1],temp[2]))
                
            dim_index = self.dim_index(drill_down_list_rows, temp[0])
            if(dim_index != None and self.model.dimension(temp[0]).hierarchy(temp[1]) \
                == self.model.dimension(drill_down_list_rows[dim_index][0]).hierarchy(drill_down_list_rows[dim_index][1])):
                
                self.model.dimension(temp[0]).hierarchies[temp[1]].levels
                index_1 = self.model.dimension(temp[0]).hierarchy(temp[1]).level_index(temp[2])
                index_2 = self.model.dimension(drill_down_list_rows[dim_index][0]).hierarchy(drill_down_list_rows[dim_index][1]).level_index(drill_down_list_rows[dim_index][2])
                if( index_1 > index_2):
                    del drill_down_list_rows[dim_index]
                    drill_down_list_rows.append((temp[0],temp[1],temp[2]))
            else:
                drill_down_list_rows.append((temp[0],temp[1],temp[2]))
            tmp_obj['dimension'] = temp[0]
            tmp_obj['hierarchy'] = temp[1]
            tmp_obj['level'] = temp[2]
            if(self.model.dimension(temp[0]).level(temp[2]).label_attribute):
                tmp_obj['label_attribute'] = self.model.dimension(temp[0]).level(temp[2]).label_attribute.name
            else:
                tmp_obj['label_attribute'] = tmp_obj['level']
            rows.append(tmp_obj)
        drill_down_list_cols = []
            
        for column in self.columns:
            
            tmp_obj = {}
            temp = str(column).split('.')
            dim_index = self.dim_index(drill_down_list, temp[0])
            if(dim_index != None and self.model.dimension(temp[0]).hierarchy(temp[1]) \
                == self.model.dimension(drill_down_list[dim_index][0]).hierarchy(drill_down_list[dim_index][1])):
                
                self.model.dimension(temp[0]).hierarchies[temp[1]].levels
                index_1 = self.model.dimension(temp[0]).hierarchy(temp[1]).level_index(temp[2])
                index_2 = self.model.dimension(drill_down_list[dim_index][0]).hierarchy(drill_down_list[dim_index][1]).level_index(drill_down_list[dim_index][2])
                if( index_1 > index_2):
                    del drill_down_list[dim_index]
                    drill_down_list.append((temp[0],temp[1],temp[2]))
            else:
                drill_down_list.append((temp[0],temp[1],temp[2]))
                
            dim_index = self.dim_index(drill_down_list_cols, temp[0])
            if(dim_index != None and self.model.dimension(temp[0]).hierarchy(temp[1]) \
                == self.model.dimension(drill_down_list_cols[dim_index][0]).hierarchy(drill_down_list_cols[dim_index][1])):
                
                self.model.dimension(temp[0]).hierarchies[temp[1]].levels
                index_1 = self.model.dimension(temp[0]).hierarchy(temp[1]).level_index(temp[2])
                index_2 = self.model.dimension(drill_down_list_cols[dim_index][0]).hierarchy(drill_down_list_cols[dim_index][1]).level_index(drill_down_list_cols[dim_index][2])
                if( index_1 > index_2):
                    del drill_down_list_cols[dim_index]
                    drill_down_list_cols.append((temp[0],temp[1],temp[2]))
            else:
                drill_down_list_cols.append((temp[0],temp[1],temp[2]))
                    
            tmp_obj['dimension'] = temp[0]
            tmp_obj['hierarchy'] = temp[1]
            tmp_obj['level'] = temp[2]
            if(self.model.dimension(temp[0]).level(temp[2]).label_attribute):
                tmp_obj['label_attribute'] = self.model.dimension(temp[0]).level(temp[2]).label_attribute.name
            else:
                tmp_obj['label_attribute'] = tmp_obj['level']
            columns.append(tmp_obj)
        
        
        self.result = self.browser.aggregate(cell,self.measures,drill_down_list)
        self.total_result = [r for r in self.browser.aggregate(cell,self.measures,drill_down_list_cols).cells]
        self.total_row_result = [r for r in self.browser.aggregate(cell,self.measures,drill_down_list_rows).cells]
        print 'going by hard way'
    
        
        measures = []
        
        for m in self.measures:
            agg = self.model.cube(self.cube_name).measure(m).aggregations[0]
            measures.append('"'+m+'_'+agg+'"')
        
        column_offset = len(columns)
        if(measures):
            column_offset = column_offset + 1
        rows_offset = len(rows)
        
        matriz = []
        self.total_row = []
        self.total_column = []
        for r in range(rows_offset):
            if(r == 0):
                self.total_row.append({"value":"Total","unique_name":"Total_Row","type":"column_footer"})
            else:
                self.total_row.append({"value":"","unique_name":"","type":"column_footer"})
        
        for i in range(column_offset):
            
            tmp_row = []
            for r in range(rows_offset):
                tmp_row.append({"value":"","unique_name":"","type":"column_header"})
                
            if(i == 0):
                self.total_column.append({"value":"Total","unique_name":"Total_Column","type":"column_header"})
                for r in range(len(rows)):
                    label_attribute = self.model.dimension(rows[r]['dimension']).level(rows[r]['level']).label
                    tmp_row[r]['value'] = label_attribute
                    tmp_row[r]['unique_name'] = 'Col_Header_' + label_attribute
                matriz.append(tmp_row)
            else:
                self.total_column.append({"value":"","unique_name":"","type":"column_header"})
                matriz.append(tmp_row)
        self.check_measures = self.check_measures_for_total(measures)           
        for values in self.result.cells:
            
            # Initializing  columns_cont
            columns_cont = 0
            temp = []
            # Adding all columns
            for i in columns:
                obj = {}
                discard , obj['unique_name'] = self.get_unique_name(i, values,self.model)
                obj['label'] = values["%s.%s" % (i['dimension'],i['label_attribute'])]
                temp.append(obj)
                columns_cont = columns_cont + 1
            measures_count = 0
            measures_index = []
            salva = []
            if(measures):
                for i in measures:
                    salva = temp[:]
                    name,agg = cubes.model.split_aggregate_ref(measures[measures_count])
                    temp.append({"label":name[1:]+"("+agg[:-1]+")","unique_name":measures[measures_count]})
                    val = self.columns_exist(temp, matriz, column_offset)
                    if(val != -1):
                        measures_index.append(val)
                    else:
                        for aux in range(columns_cont + 1):
                            matriz[aux].append({"value":temp[aux]['label'],"unique_name":temp[aux]['unique_name'],"type":"column_header"})
                        measures_index.append(len(matriz[0])-1)
                        self.set_row_total(temp, columns)
                    temp = salva[:]
                    measures_count = measures_count + 1
                    #columns_cont = columns_cont + 1
            else:
                if(temp):
                    val = self.columns_exist(temp, matriz, column_offset)
                    if(val == -1):
                        for aux in range(columns_cont):
                            matriz[aux].append({"value":temp[aux]['label'],"unique_name":temp[aux]['unique_name'],"type":"column_header"})
                        self.set_row_total(temp, columns)
            temp = []
            aux_array = []
            if((len(rows)==0) & (len(measures) != 0)):
                
                self.set_column_total(None,rows,measures)
                if(len(matriz) > (len(columns)+1)):
                    for aux in range(len(measures_index)):
                        matriz[len(columns)+1].append({"value":str(values[measures[aux]]),"unique_name":str(values[measures[aux]]),"type":"data"})
                else:
                    matriz.append([])
                    for aux in range(len(measures_index)):
                        matriz[len(columns)+1].append({"value":str(values[measures[aux]]),"unique_name":str(values[measures[aux]]),"type":"data"})
            else:
                for r in rows:
                    discard , u_name = self.get_unique_name(r, values,self.model)
                    temp.append({"value":values[r['dimension']+'.'+r['label_attribute']],'unique_name':u_name,"type":"row_header"})
                    obj = {'unique_name':u_name,'label':values[r['dimension']+'.'+r['label_attribute']]}
                    aux_array.append(obj)
                val = self.rows_exist(aux_array, matriz, rows_offset)
                if(val != -1):
                    for aux in range(len(measures_index)):
                        
                        if(measures_index[aux] >= len(matriz[val])):
                            for x in range(((measures_index[aux] - len(matriz[val]))+1)):
                                matriz[val].append({"value":"0","type":"data"})
                            matriz[val][measures_index[aux]] = {"value":str(values[measures[aux]]),"unique_name":str(values[measures[aux]]),"type":"data"}
                        else:
                            matriz[val][measures_index[aux]] = {"value":str(values[measures[aux]]),"unique_name":str(values[measures[aux]]),"type":"data"}
                else:
                    for aux in range(len(measures_index)):
                        if(measures_index[aux] == len(temp)):
                            temp.append({"value":str(values[measures[aux]]),"type":"data"})
                        else:
                            for u in  range(((measures_index[aux] - len(temp))+1)):
                                temp.append({"value":"0","type":"data"})
                            temp[measures_index[aux]] = {"value":str(values[measures[aux]]),"unique_name":str(values[measures[aux]]),"type":"data"}
                    if(temp):
                        matriz.append(temp)
                        self.set_column_total(aux_array,rows,measures)
        for aux in range(1,len(matriz)):
            if(len(matriz[aux]) < len(matriz[0])):
                for x in range(len(matriz[0]) - len(matriz[aux])):
                    matriz[aux].append({"value":"0","type":"data"})
        
        
        for row in range(len(matriz)):
            matriz[row].append(self.total_column[row])
            
        self.set_master_total(measures)            
        matriz.append(self.total_row)
        matriz.append(self.get_html_table_mode(matriz, len(self.columns),len(self.rows),len(self.measures)))
        cache.set(string_chache,matriz)
        return matriz
    
    def set_master_total(self,measures):
        total = 0    
        for m in measures:
            total += self.result.summary[m] or 0
        if not self.check_measures: 
           self.total_row.append({"value":"","unique_name":"","type":"column_footer"})
        else:
           self.total_row.append({"value":str(total),"unique_name":str(total),"type":"column_footer"}) 
        
    def check_measures_for_total(self,measures):
        
        if len(measures)>1:
            for i in range(len(measures)-1):
                name,agg_base = cubes.model.split_aggregate_ref(measures[i])
                for n in range(i+1,len(measures)):
                    name,agg = cubes.model.split_aggregate_ref(measures[n])
                    if agg != agg_base or agg_base != 'sum"':
                       return False
        return True
          
    def set_row_total(self,unique_name,columns):
        
        if(len(columns) == 0):
           if not self.check_measures: 
               self.total_row.append({"value":"","unique_name":"","type":"column_footer"})
           else:
               self.total_row.append({"value":str(self.result.summary[unique_name[0]['unique_name']]),"unique_name":str(unique_name[0]['unique_name']),"type":"column_footer"}) 
           return
        if(len(unique_name) != len(columns)):
            for value in self.total_result:
                flag = True
                for i in range(len(unique_name)-1):
                    if(value[columns[i]['dimension']+'.'+columns[i]['label_attribute']] != unique_name[i]['label']):
                        flag = False
                        break
                if(flag and columns):
                        if not self.check_measures: 
                           self.total_row.append({"value":"","unique_name":"","type":"column_footer"})
                        else:
                           self.total_row.append({"value":str(value[unique_name[-1]['unique_name']]),"unique_name":str(value[unique_name[-1]['unique_name']]),"type":"column_footer"})
                        #self.total_result.remove(value)
                        return
        if not self.check_measures: 
           self.total_row.append({"value":"","unique_name":"","type":"column_footer"})
        else:
           self.total_row.append({"value":"0","unique_name":"0","type":"column_footer"})
        
    def set_column_total(self,unique_name,rows,measures):
        
        if(len(rows) == 0):
           total = 0
           for m in measures:
               total += self.result.summary[m]
           if not self.check_measures: 
               self.total_column.append({"value":"","unique_name":"","type":"column_footer"})
           else:
               self.total_column.append({"value":str(total),"unique_name":str(total),"type":"data"}) 
           return
        for value in self.total_row_result:
            flag = True
            for i in range(len(unique_name)):
                if(value[rows[i]['dimension']+'.'+rows[i]['label_attribute']] != unique_name[i]['label']):
                    flag = False
                    break
            if(flag):
                total = 0
                for m in measures:
                    if(value[m]):
                        total += value[m]
                if not self.check_measures: 
                    self.total_column.append({"value":"","unique_name":"","type":"column_footer"})
                else:
                    self.total_column.append({"value":str(total),"unique_name":str(total),"type":"data"})
                return
        if not self.check_measures: 
           self.total_column.append({"value":"","unique_name":"","type":"column_footer"})
        else:
           self.total_column.append({"value":"0","unique_name":"0","type":"data"})
        

    def get_html_table_mode(self,matriz,column_count,rows_count,measures_count):
        
        table = "<table id='base_table'>" #style='border: 1px solid gray'
        if(column_count == 0 and measures_count == 0):
                       
                table += "<thead><tr>"
                for th in range(len(matriz[0])-1):
                    table += "<th>-</th>"
                table += "</thead><tbody>"
                for i in range(len(matriz)-1):
                    table += "<tr>";
                    for z in range(len(matriz[i])-1):
                        table += "<td>"+matriz[i][z]["value"]+"</td>"
                table += "</tbody></table>"
            
        elif(rows_count == 0 and measures_count == 0):
                       
                table += "<thead>"
                for i in range(len(matriz)-1):
                    table += "<tr><th>-</th>"
                    for z in range(len(matriz[i])-1):
                        table += "<th>"+matriz[i][z]["value"]+"</th>"
                    table+= "</tr>"
                table += "</thead><tbody><tr><td>-</td>"
                for i in range(len(matriz[0])-1):
                    table += "<td>-</td>"
                table+= "</tr></tbody></table>"
                   
        elif(rows_count == 0 and measures_count != 0):
                    
                table += "<thead>"
                for i in range(len(matriz)-1):
                    table += "<tr><th>-</th>"
                    for z in range(len(matriz[i])):
                        table += "<th>"+matriz[i][z]["value"]+"</th>"
                    table+= "</tr>";
                    if((i+2)==len(matriz)-1):
                        break
                  
                table += "</thead><tbody><tr><td>-</td>"
                for z in range(len(matriz[-2])):
                    table += "<td style='text-align:left'>"+self.format_number(matriz[-2][z]["value"])+"</td>"
                table+= "</tr></tbody></table>"
                   
        else:
                flag = column_count -1
                if(measures_count != 0):
                     flag = flag + 1
                table += "<thead>"
                for i in range(len(matriz)-1):
                   table += "<tr>"
                   for z in range(len(matriz[i])):
                     
                       if(matriz[i][z]["type"]=="column_header"):
                           table += "<th>"+matriz[i][z]["value"]+"</th>"
                       elif(z > rows_count -1):
                           table += "<td>"+self.format_number(matriz[i][z]["value"])+"</td>"
                       else:
                           table += "<td>"+matriz[i][z]["value"]+"</td>"
                   table += "</tr>"
                   if(i == (flag)):
                     table += "</thead><tbody>"
                if(not table.endswith('<tbody>')):
                    table += "</thead><tbody>"
                table += "</tbody></table>"
                footer = "<tfoot><tr>"
                for td in matriz[-1]:
                    footer += "<td>" + self.format_number(td['value'])+"</td>"
                footer += "</tr></tfoot>"
                table_split = table.split("</thead>")
                table = table_split[0] + "</thead>" + footer + table_split[1]     
        return table
        

    def columns_exist(self,dic,matriz,column_offset):
            
        first_array = matriz[0]
        count = 0
        for n in range(len(first_array)):
            
            count = 0
            for d in range(column_offset):
                if(dic[d]['unique_name'] == matriz[d][n]["unique_name"]):
                    count = count + 1
                else:
                    break
            if(count == column_offset):
                return n
        return -1
    
    def rows_exist(self,dic_r,matriz,rows_offset):
        
        if(len(dic_r) == 0):
            return -1   
        count = 0
        for n in range(len(matriz)):
            
            count = 0
            for d in range(rows_offset):
                if(dic_r[d]['unique_name'] == matriz[n][d]["unique_name"]):
                    count = count + 1
                else:
                    break
            if(count == rows_offset):
                return n
        return -1
    #This function return the name and unique name of one member
    def get_unique_name(self,r_o_c,values,model):
        
        dim_name = r_o_c['dimension']
        model.dimension(dim_name).hierarchies[r_o_c['hierarchy']].levels
        dimension =  model.dimension(r_o_c['dimension'])
        hierarchy = dimension.hierarchy(r_o_c['hierarchy'])
        level = dimension.level(r_o_c['level'])
        path = []
        #label_path = []
        #label_path.append( str(values[r_o_c['dimension']+'.'+r_o_c['label_attribute']]) )
        path.append(values[dimension.name+'.'+level.key.name])
        level_aux = level
        while(hierarchy.level_index(level_aux) != 0):
            
            level_aux = hierarchy.previous_level(level_aux)
            #label_path.append(values[dimension.name +'.'+ level.label_attribute.name])
            path.append(values[dimension.name +'.'+ level_aux.key.name])
        path.reverse()
        #label_path.reverse()
        #result_label = '.'.join(label_path)
        result = '.'.join(map(str,path))
        if(level.label_attribute):
            result_label = values[dimension.name+'.'+level.label_attribute.name]
        else:
            result_label = result
        return result_label,result
    
    def clean_cache(self):
        
        cache = Cache()
        return cache.flush()
    #TODO: Filtros de niveles de la misma dimension
    def apply_filters_to_cell(self,cell,filters):
        
        while filters :
            
            dimension = filters[0].level.hierarchy_id.dimension_id.name
            tmp = []
            set = []
            for filter in filters:
                if(filter.level.hierarchy_id.dimension_id.name == dimension):
                    if(filter.action == 'exclude'):
                        exclude,values = self.members(filter.level.name, filter.level.hierarchy_id.name, filter.level.hierarchy_id.dimension_id.name)
                        unique_members = [m.unique_name for m in filter.member_ids]
                        member_ids = [v for v in values if v not in unique_members]
                        set.extend([ v.split('.') for v in member_ids])
                        tmp.append(filter)
                    else:
                        set.extend([ v.unique_name.split('.') for v in filter.member_ids])
                        tmp.append(filter)
            for f in tmp:
                filters.remove(f)
            cell = cell.slice(cubes.SetCut(dimension,set))    
        return cell
    
    def format_number(self,number):
        
#        string_number = str(number)
#        string_number = string_number.replace('.',',')
#        inicio = string_number[:string_number.index(',')]
#        end = string_number[string_number.index(','):]
#        i = len(start) - 3
#        out = start
#        while i > 0 :
#            
#            ini = out[:i]
#            f = out[i:]
#            out = ini+'.'+f
#            i = i-3
#            
#        return out + end
        
        try:
             f_number = float(number)
             return '{:0,.2f}'.format(f_number)
        except:
             return number
    def dim_index(self,list,value):
        
        for l in range(len(list)):
            if(list[l][0] == value):
                return l
        return None
        
            
        
        
                    
                    
                