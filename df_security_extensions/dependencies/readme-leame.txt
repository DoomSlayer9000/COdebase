En la carpeta df_utils se incluyen utilitarios para producir la clave encriptada del admin 

existen dos versiones 
- una en html que puede ejecutarse cargando el fichero en un navegador
- una en python que puede ejecutarse desde una consola ya sea ms-dos  o una consola linux


Como funciona  lo  de  tener  encriptada  la clave  del superusario.


En el fichero de configuración normal de openerp la clave del superusario(Master password) se encontraba en claro, lo cual es una debilidad de seguridad. Después de instalado este módulo la clave de del superusario no se va a encontrar en claro en el fichero de configuración: en su lugar se encontrara un hash de la clave.

Para producir este hash se proporcionan 2 variantes una con 1 utilitario python (a ejecutar por línea de comandos) y la otra con un archivo HTML con javascript que al ser cargado en un navegador producirá el hash de la clave. 

Ambas versiones de utilitario  parten de una clave  y producen el hash o encriptado de ella, el hash o encriptado  es lo que se pone en el fichero de configuración y la clave para crear, borrar, restablecer,  o hacer backups es la que se uso como clave.

Ejemplo:

Contraseña maestra      Admin.11      

En el fichero de configuración se pondría 

admin_passwd = a5853a5152ac9c1508c6702da0bb9960

OJO: 
 sin espacios al final 

 Y a la hora  crear Base de Datos, borrar Base de Datos,   restablecer Base de Datos, o hacer backups de Base de Datos la  clave es Admin.11 


Nota:
   En Linux  cuando se esta ejecutando el openerp como un usuario normal el fichero de configuración  se llama .openerp_serverrc  que esta en el directorio HOME del usuario como un fichero oculto por defecto a menos que se esté ejecutando con argumentos de línea de comandos
