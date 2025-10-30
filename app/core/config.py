from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    """
    应用配置类，从环境变量或 .env 文件中加载配置。
    """
    # 定义配置字段及其默认值
    # 这些默认值会在 .env 文件或环境变量中找不到对应值时使用
    PROJECT_NAME: str = "Default Todo App"
    DATABASE_URL: str = "sqlite:///./default_todo.db"

    # Pydantic V2+ 的推荐做法: 使用 SettingsConfigDict 进行配置
    # 它提供了类型提示和自动补全，使配置更清晰
    model_config = SettingsConfigDict(
        env_file=".env",            # 指定要加载的 .env 文件名
        env_file_encoding='utf-8'   # 明确文件编码
    )

# 创建配置实例
# 实例化时，pydantic-settings 会自动完成所有加载工作
settings = Settings()

# (可选) 验证加载结果
if __name__ == "__main__":
    print(f"Project Name: {settings.PROJECT_NAME}")
    print(f"Database URL: {settings.DATABASE_URL}")