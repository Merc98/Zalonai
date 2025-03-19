package main

import (
	"context"
	"flag"
	"net/http"
	"os"
	"os/signal"
	"syscall"
	"time"

	"zalo-ai-assistant/backend/internal/database"
	"zalo-ai-assistant/backend/internal/logger"
	"zalo-ai-assistant/backend/pkg/config"

	"github.com/gin-gonic/gin"
	"go.uber.org/zap"
)

func main() {
	// Parse command line flags
	configPath := flag.String("config", "", "Path to configuration file")
	flag.Parse()

	// Load configuration
	cfg, err := config.LoadConfig(*configPath)
	if err != nil {
		panic("Failed to load configuration: " + err.Error())
	}

	// Initialize logger
	if err := logger.InitLogger(logger.Config{
		Level: cfg.Log.Level,
		File:  cfg.Log.File,
	}); err != nil {
		panic("Failed to initialize logger: " + err.Error())
	}
	defer logger.Log.Sync()

	// Set Gin mode based on configuration
	switch cfg.Server.Mode {
	case "production":
		gin.SetMode(gin.ReleaseMode)
	case "test":
		gin.SetMode(gin.TestMode)
	default:
		gin.SetMode(gin.DebugMode)
	}

	// Connect to database
	_, err = database.NewPostgresDB(cfg.Database)
	if err != nil {
		logger.Fatal("Failed to connect to database", zap.Error(err))
	}

	// Create a new Gin router
	router := gin.New()

	// Add middleware
	router.Use(gin.Recovery())
	router.Use(loggerMiddleware())

	// Health check
	router.GET("/health", func(c *gin.Context) {
		c.JSON(http.StatusOK, gin.H{
			"status":    "ok",
			"service":   "auth-service",
			"timestamp": time.Now().Unix(),
		})
	})

	// Auth API endpoints
	router.POST("/login", handleLogin)
	router.POST("/register", handleRegister)
	router.POST("/validate", handleValidateToken)
	router.POST("/refresh", handleRefreshToken)

	// Create HTTP server
	srv := &http.Server{
		Addr:         cfg.Server.Host + ":" + cfg.Server.Port,
		Handler:      router,
		ReadTimeout:  time.Duration(cfg.Server.ReadTimeout) * time.Second,
		WriteTimeout: time.Duration(cfg.Server.WriteTimeout) * time.Second,
	}

	// Start server in a goroutine
	go func() {
		logger.Info("Starting Auth Service server", zap.String("addr", srv.Addr))
		if err := srv.ListenAndServe(); err != nil && err != http.ErrServerClosed {
			logger.Fatal("Failed to start server", zap.Error(err))
		}
	}()

	// Wait for interrupt signal to gracefully shutdown the server
	quit := make(chan os.Signal, 1)
	signal.Notify(quit, syscall.SIGINT, syscall.SIGTERM)
	<-quit

	logger.Info("Shutting down server...")

	// Create deadline for shutdown
	ctx, cancel := context.WithTimeout(context.Background(), 10*time.Second)
	defer cancel()

	// Shutdown server
	if err := srv.Shutdown(ctx); err != nil {
		logger.Fatal("Server forced to shutdown", zap.Error(err))
	}

	logger.Info("Server exited gracefully")
}

// Middleware for logging requests
func loggerMiddleware() gin.HandlerFunc {
	return func(c *gin.Context) {
		start := time.Now()
		path := c.Request.URL.Path
		method := c.Request.Method

		// Process request
		c.Next()

		// Log after request
		latency := time.Since(start)
		statusCode := c.Writer.Status()
		clientIP := c.ClientIP()

		logger.Info("Request processed",
			zap.String("method", method),
			zap.String("path", path),
			zap.Int("status", statusCode),
			zap.String("ip", clientIP),
			zap.Duration("latency", latency),
		)
	}
}

// Handler functions
func handleLogin(c *gin.Context) {
	// TODO: Implement login logic
	// 1. Validate user credentials against database
	// 2. Generate JWT token if valid
	// 3. Return token in response

	// Placeholder response
	c.JSON(http.StatusOK, gin.H{
		"access_token":  "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIiwibmFtZSI6IkpvaG4gRG9lIiwiaWF0IjoxNTE2MjM5MDIyfQ.SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c",
		"refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIiwibmFtZSI6IkpvaG4gRG9lIiwiaWF0IjoxNTE2MjM5MDIyfQ.SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c",
		"token_type":    "Bearer",
		"expires_in":    3600,
	})
}

func handleRegister(c *gin.Context) {
	// TODO: Implement registration logic
	// 1. Validate registration data
	// 2. Check if user exists
	// 3. Create new user in database
	// 4. Generate JWT token
	// 5. Return token in response

	// Placeholder response
	c.JSON(http.StatusOK, gin.H{
		"message": "User registered successfully",
		"user_id": "user-123",
	})
}

func handleValidateToken(c *gin.Context) {
	// TODO: Implement token validation logic
	// 1. Extract token from request
	// 2. Validate token (signature, expiration, etc.)
	// 3. Return validation result

	// Placeholder response
	c.JSON(http.StatusOK, gin.H{
		"valid": true,
		"user_id": "user-123",
		"exp": time.Now().Add(time.Hour).Unix(),
	})
}

func handleRefreshToken(c *gin.Context) {
	// TODO: Implement token refresh logic
	// 1. Extract refresh token from request
	// 2. Validate refresh token
	// 3. Generate new access token
	// 4. Return new tokens in response

	// Placeholder response
	c.JSON(http.StatusOK, gin.H{
		"access_token":  "new-access-token",
		"refresh_token": "new-refresh-token",
		"token_type":    "Bearer",
		"expires_in":    3600,
	})
}