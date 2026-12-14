"Cria a aplicação"
from fastmcp import FastMCP
from .midlleware import Midlleware
from .tools.route import get_tools
from src.logs.logs import logger 
from .lifespan import lifespan, set_schema
from src.schema import SchemaYaml

class McpApp:

    def __init__(self, schema:SchemaYaml)->None:

        self.schema = schema
        set_schema(schema=schema)
        self.app = FastMCP(name="Ancor Mcp", 
                           middleware=[Midlleware(self.schema.config.rate_limit, self.schema.config.global_rate_limit,
                                                 self.schema.config.api_key)],
                                                 lifespan=lifespan)


    #Adiciona as tools
    def _tools_(self) -> None:

        tools = get_tools()

        for name, tool in tools.items():

            logger.info(f"include {name} tools")
            self.app.mount(tool)


    #Inicia o servidor
    def run(self) -> None:

        self._tools_()

        self.app.run(
            transport="http",
            show_banner=False, 
            log_level="critical",
            host=self.schema.config.host,
            port=self.schema.config.port
        )

    



    
        