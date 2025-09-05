"""SQL parser using SQLGlot."""

from typing import Optional, List, Dict, Any
import sqlglot
from sqlglot import exp, parse_one
from sqlglot.errors import ParseError


class SQLParser:
    """Parser for SQL queries supporting multiple dialects."""

    SUPPORTED_DIALECTS = [
        "postgres",
        "mysql",
        "sqlite",
        "bigquery",
        "snowflake",
        "redshift",
        "mssql",
        "oracle",
        "clickhouse",
    ]

    def __init__(self, dialect: str = "generic") -> None:
        """
        Initialize the SQL parser.

        Args:
            dialect: SQL dialect to use for parsing
        """
        self.dialect = dialect if dialect != "generic" else None

    def parse(self, sql: str) -> Optional[exp.Expression]:
        """
        Parse a SQL query into an AST.

        Args:
            sql: SQL query string

        Returns:
            Parsed expression tree or None if parsing fails
        """
        try:
            return parse_one(sql, read=self.dialect)
        except ParseError:
            return None

    def is_valid(self, sql: str) -> bool:
        """
        Check if SQL is syntactically valid.

        Args:
            sql: SQL query string

        Returns:
            True if valid, False otherwise
        """
        return self.parse(sql) is not None

    def get_tables(self, sql: str) -> List[str]:
        """
        Extract all table names from a SQL query.

        Args:
            sql: SQL query string

        Returns:
            List of table names
        """
        ast = self.parse(sql)
        if not ast:
            return []

        tables = []
        for table in ast.find_all(exp.Table):
            table_name = table.name
            if table_name:
                tables.append(table_name)
        return list(set(tables))

    def get_columns(self, sql: str) -> List[str]:
        """
        Extract all column references from a SQL query.

        Args:
            sql: SQL query string

        Returns:
            List of column names
        """
        ast = self.parse(sql)
        if not ast:
            return []

        columns = []
        for col in ast.find_all(exp.Column):
            col_name = col.name
            if col_name:
                columns.append(col_name)
        return list(set(columns))

    def has_select_star(self, sql: str) -> bool:
        """
        Check if query contains SELECT *.

        Args:
            sql: SQL query string

        Returns:
            True if contains SELECT *, False otherwise
        """
        ast = self.parse(sql)
        if not ast:
            return False

        for star in ast.find_all(exp.Star):
            return True
        return False

    def get_query_type(self, sql: str) -> Optional[str]:
        """
        Determine the type of SQL query.

        Args:
            sql: SQL query string

        Returns:
            Query type (SELECT, INSERT, UPDATE, DELETE, etc.) or None
        """
        ast = self.parse(sql)
        if not ast:
            return None

        if isinstance(ast, exp.Select):
            return "SELECT"
        elif isinstance(ast, exp.Insert):
            return "INSERT"
        elif isinstance(ast, exp.Update):
            return "UPDATE"
        elif isinstance(ast, exp.Delete):
            return "DELETE"
        elif isinstance(ast, exp.Create):
            return "CREATE"
        elif isinstance(ast, exp.Drop):
            return "DROP"
        elif isinstance(ast, exp.Alter):
            return "ALTER"
        else:
            return ast.__class__.__name__.upper()

    def get_joins(self, sql: str) -> List[Dict[str, Any]]:
        """
        Extract JOIN information from query.

        Args:
            sql: SQL query string

        Returns:
            List of join information dictionaries
        """
        ast = self.parse(sql)
        if not ast:
            return []

        joins = []
        for join in ast.find_all(exp.Join):
            join_info = {
                "type": join.side if join.side else "INNER",
                "table": str(join.this) if join.this else None,
            }
            joins.append(join_info)
        return joins

    def get_where_conditions(self, sql: str) -> List[str]:
        """
        Extract WHERE clause conditions.

        Args:
            sql: SQL query string

        Returns:
            List of condition strings
        """
        ast = self.parse(sql)
        if not ast:
            return []

        conditions = []
        for where in ast.find_all(exp.Where):
            if where.this:
                conditions.append(str(where.this))
        return conditions

    def format_sql(self, sql: str, pretty: bool = True) -> str:
        """
        Format SQL query.

        Args:
            sql: SQL query string
            pretty: Whether to pretty-print

        Returns:
            Formatted SQL string
        """
        ast = self.parse(sql)
        if not ast:
            return sql

        return ast.sql(dialect=self.dialect, pretty=pretty)

    def extract_metadata(self, sql: str) -> Dict[str, Any]:
        """
        Extract comprehensive metadata from SQL query.

        Args:
            sql: SQL query string

        Returns:
            Dictionary containing query metadata
        """
        return {
            "query_type": self.get_query_type(sql),
            "tables": self.get_tables(sql),
            "columns": self.get_columns(sql),
            "joins": self.get_joins(sql),
            "has_select_star": self.has_select_star(sql),
            "where_conditions": self.get_where_conditions(sql),
            "is_valid": self.is_valid(sql),
        }
