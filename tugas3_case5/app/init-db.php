<?php
$dbPath = '/var/www/html/data/todos.db';

try {
    $dataDir = dirname($dbPath);
    if (!is_dir($dataDir)) {
        mkdir($dataDir, 0777, true);
    }
    
    $pdo = new PDO("sqlite:$dbPath");
    $pdo->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);
    
    $pdo->exec("
        CREATE TABLE IF NOT EXISTS todos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            completed INTEGER DEFAULT 0,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ");
    
    $stmt = $pdo->query("SELECT COUNT(*) FROM todos");
    $count = $stmt->fetchColumn();
    
    if ($count == 0) {
        $stmt = $pdo->prepare("INSERT INTO todos (title, description) VALUES (?, ?)");
        
        $sampleTodos = [
            ['Welcome to Todo App', 'This is your first todo item. You can edit or delete it.'],
            ['Check the Dashboard', 'Visit the dashboard to see real-time statistics'],
            ['Test the API', 'Try the RESTful API endpoints for integration']
        ];
        
        foreach ($sampleTodos as $todo) {
            $stmt->execute($todo);
        }
        
        echo "Sample todos created\n";
    }
    
    echo "Database initialized successfully!\n";
    
} catch (Exception $e) {
    echo "Error initializing database: " . $e->getMessage() . "\n";
    exit(1);
}
