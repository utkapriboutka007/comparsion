# comparsion

Для примера используйте дамп Авиаперевозки с сайта postgresql
```
https://postgrespro.ru/docs/postgrespro/current/demodb-bookings-installation
```


Для начала нужно выгрузить комментарии к колонкам  
- Запрос всех колонок и комментарий к ним
```sql
SELECT 
    t.table_schema as schema_name,
    t.table_name,
    c.column_name,
    col_description(
        (SELECT oid FROM pg_class WHERE relname = t.table_name), 
        c.ordinal_position
    ) AS comment
FROM information_schema.tables t
JOIN information_schema.columns c 
    ON c.table_name = t.table_name 
    AND c.table_schema = t.table_schema
LEFT JOIN pg_class pc ON pc.relname = t.table_name
LEFT JOIN pg_description pgd ON pgd.objoid = pc.oid 
    AND pgd.objsubid = 0
WHERE t.table_schema NOT IN ('information_schema', 'pg_catalog')
    AND t.table_type = 'BASE TABLE'
ORDER BY t.table_schema, t.table_name, c.ordinal_position;
```
Этот файл нужно сохранить в csv и положить в папку data в корне  
И запустить скрипт.