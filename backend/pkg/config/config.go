package config

import (
	"fmt"
	"strings"

	"zalo-ai-assistant/backend/internal/database"

	"github.com/spf13/viper"
)

// Config holds all configuration for the application
type Config struct {
	Server   ServerConfig
	Database database.Config
	JWT      JWTConfig
	Redis    RedisConfig
	Kafka    KafkaConfig
	AI       AIConfig
	Log      LogConfig
}

// ServerConfig holds the configuration for the server
type ServerConfig struct {
	Port         string
	Host         string
	ReadTimeout  int
	WriteTimeout int
	Mode         string
}

// JWTConfig holds the configuration for JWT
type JWTConfig struct {
	Secret            string
	AccessExpiration  int // in minutes
	RefreshExpiration int // in days
	Issuer            string
}

// RedisConfig holds the configuration for Redis
type RedisConfig struct {
	Host     string
	Port     string
	Password string
	DB       int
}

// KafkaConfig holds the configuration for Kafka
type KafkaConfig struct {
	Brokers []string
	Topic   string
	GroupID string
}

// AIConfig holds the configuration for AI services
type AIConfig struct {
	OpenAIAPIKey      string
	DefaultModel      string
	MaxTokens         int
	TemperatureDefault float64
}

// LogConfig holds the configuration for logging
type LogConfig struct {
	Level string
	File  string
}

// LoadConfig loads the configuration from environment variables and config files
func LoadConfig(configPath string) (*Config, error) {
	v := viper.New()

	// Set default values
	setDefaults(v)

	// Read from environment variables
	v.AutomaticEnv()
	v.SetEnvKeyReplacer(strings.NewReplacer(".", "_"))

	// Read from config file if specified
	if configPath != "" {
		v.SetConfigFile(configPath)
		if err := v.ReadInConfig(); err != nil {
			return nil, fmt.Errorf("error reading config file: %w", err)
		}
	}

	var config Config
	if err := v.Unmarshal(&config); err != nil {
		return nil, fmt.Errorf("error unmarshalling config: %w", err)
	}

	return &config, nil
}

// setDefaults sets default values for configuration
func setDefaults(v *viper.Viper) {
	// Server defaults
	v.SetDefault("server.port", "8080")
	v.SetDefault("server.host", "0.0.0.0")
	v.SetDefault("server.readTimeout", 10)
	v.SetDefault("server.writeTimeout", 10)
	v.SetDefault("server.mode", "development")

	// Database defaults
	v.SetDefault("database.host", "localhost")
	v.SetDefault("database.port", "5432")
	v.SetDefault("database.user", "postgres")
	v.SetDefault("database.password", "postgres")
	v.SetDefault("database.dbname", "zaloai")
	v.SetDefault("database.sslmode", "disable")

	// JWT defaults
	v.SetDefault("jwt.secret", "your-secret-key")
	v.SetDefault("jwt.accessExpiration", 60)     // 60 minutes
	v.SetDefault("jwt.refreshExpiration", 7)     // 7 days
	v.SetDefault("jwt.issuer", "zaloai-backend")

	// Redis defaults
	v.SetDefault("redis.host", "localhost")
	v.SetDefault("redis.port", "6379")
	v.SetDefault("redis.password", "")
	v.SetDefault("redis.db", 0)

	// Kafka defaults
	v.SetDefault("kafka.brokers", []string{"localhost:9092"})
	v.SetDefault("kafka.topic", "zaloai-messages")
	v.SetDefault("kafka.groupID", "zaloai-group")

	// AI defaults
	v.SetDefault("ai.openAIAPIKey", "")
	v.SetDefault("ai.defaultModel", "gpt-3.5-turbo")
	v.SetDefault("ai.maxTokens", 4096)
	v.SetDefault("ai.temperatureDefault", 0.7)

	// Log defaults
	v.SetDefault("log.level", "info")
	v.SetDefault("log.file", "")
} 