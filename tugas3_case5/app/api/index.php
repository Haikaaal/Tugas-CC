<?php
header('Content-Type: application/json');
header('Access-Control-Allow-Origin: *');
header('Access-Control-Allow-Methods: GET, POST, PUT, DELETE, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type');

if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
    http_response_code(200);
    exit;
}

class TodoAPI {
    private $db;
    
    public function __construct() {
        try {
            $this->db = new PDO('sqlite:/var/www/html/data/todos.db');
            $this->db->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);
        } catch (PDOException $e) {
            $this->sendError('Database connection failed: ' . $e->getMessage(), 500);
        }
    }
    
    public function handleRequest() {
        $method = $_SERVER['REQUEST_METHOD'];
        $path = parse_url($_SERVER['REQUEST_URI'], PHP_URL_PATH);
        $path = str_replace('/api/', '', $path);
        $pathParts = explode('/', trim($path, '/'));
        
        try {
            switch ($pathParts[0]) {
                case 'todos':
                    $this->handleTodos($method, $pathParts);
                    break;
                case 'stats':
                    $this->handleStats($method);
                    break;
                default:
                    $this->sendError('Endpoint not found', 404);
            }
        } catch (Exception $e) {
            $this->sendError('Internal server error: ' . $e->getMessage(), 500);
        }
    }
    
    private function handleTodos($method, $pathParts) {
        switch ($method) {
            case 'GET':
                if (isset($pathParts[1])) {
                    $this->getTodo($pathParts[1]);
                } else {
                    $this->getAllTodos();
                }
                break;
            case 'POST':
                $this->createTodo();
                break;
            case 'PUT':
                if (isset($pathParts[1])) {
                    $this->updateTodo($pathParts[1]);
                } else {
                    $this->sendError('Todo ID required', 400);
                }
                break;
            case 'DELETE':
                if (isset($pathParts[1])) {
                    $this->deleteTodo($pathParts[1]);
                } else {
                    $this->sendError('Todo ID required', 400);
                }
                break;
            default:
                $this->sendError('Method not allowed', 405);
        }
    }
    
    private function handleStats($method) {
        if ($method === 'GET') {
            $this->getStats();
        } else {
            $this->sendError('Method not allowed', 405);
        }
    }
    
    private function getAllTodos() {
        $stmt = $this->db->query('SELECT * FROM todos ORDER BY created_at DESC');
        $todos = $stmt->fetchAll(PDO::FETCH_ASSOC);
        
        foreach ($todos as &$todo) {
            $todo['completed'] = (bool) $todo['completed'];
        }
        
        $this->sendSuccess($todos);
    }
    
    private function getTodo($id) {
        $stmt = $this->db->prepare('SELECT * FROM todos WHERE id = ?');
        $stmt->execute([$id]);
        $todo = $stmt->fetch(PDO::FETCH_ASSOC);
        
        if ($todo) {
            $todo['completed'] = (bool) $todo['completed'];
            $this->sendSuccess($todo);
        } else {
            $this->sendError('Todo not found', 404);
        }
    }
    
    private function createTodo() {
        $input = json_decode(file_get_contents('php://input'), true);
        
        if (!isset($input['title']) || trim($input['title']) === '') {
            $this->sendError('Title is required', 400);
            return;
        }
        
        $title = trim($input['title']);
        $description = isset($input['description']) ? trim($input['description']) : '';
        
        $stmt = $this->db->prepare('INSERT INTO todos (title, description) VALUES (?, ?)');
        $stmt->execute([$title, $description]);
        
        $todoId = $this->db->lastInsertId();
        
        $this->getTodo($todoId);
    }
    
    private function updateTodo($id) {
        $input = json_decode(file_get_contents('php://input'), true);
        
        $stmt = $this->db->prepare('SELECT title FROM todos WHERE id = ?');
        $stmt->execute([$id]);
        $existing = $stmt->fetch(PDO::FETCH_ASSOC);
        
        if (!$existing) {
            $this->sendError('Todo not found', 404);
            return;
        }
        
        $updates = [];
        $values = [];
        
        if (isset($input['title'])) {
            $updates[] = 'title = ?';
            $values[] = trim($input['title']);
        }
        
        if (isset($input['description'])) {
            $updates[] = 'description = ?';
            $values[] = trim($input['description']);
        }
        
        if (isset($input['completed'])) {
            $updates[] = 'completed = ?';
            $values[] = $input['completed'] ? 1 : 0;
        }
        
        if (!empty($updates)) {
            $updates[] = 'updated_at = CURRENT_TIMESTAMP';
            $values[] = $id;
            
            $sql = 'UPDATE todos SET ' . implode(', ', $updates) . ' WHERE id = ?';
            $stmt = $this->db->prepare($sql);
            $stmt->execute($values);
        }
        
        $this->getTodo($id);
    }
    
    private function deleteTodo($id) {
        $stmt = $this->db->prepare('SELECT title FROM todos WHERE id = ?');
        $stmt->execute([$id]);
        $todo = $stmt->fetch(PDO::FETCH_ASSOC);
        
        if (!$todo) {
            $this->sendError('Todo not found', 404);
            return;
        }
        
        $stmt = $this->db->prepare('DELETE FROM todos WHERE id = ?');
        $stmt->execute([$id]);
        
        $this->sendSuccess(['message' => 'Todo deleted successfully']);
    }
    
    private function getStats() {
        $stats = [];
        
        $stmt = $this->db->query('SELECT COUNT(*) as total FROM todos');
        $stats['total'] = (int) $stmt->fetchColumn();
        
        $stmt = $this->db->query('SELECT COUNT(*) as completed FROM todos WHERE completed = 1');
        $stats['completed'] = (int) $stmt->fetchColumn();
        
        $stats['pending'] = $stats['total'] - $stats['completed'];

        $stats['completion_rate'] = $stats['total'] > 0 ? 
            round(($stats['completed'] / $stats['total']) * 100, 1) : 0;
        
        $this->sendSuccess($stats);
    }
    
    private function sendSuccess($data, $code = 200) {
        http_response_code($code);
        echo json_encode([
            'success' => true,
            'data' => $data,
            'timestamp' => date('c')
        ]);
        exit;
    }
    
    private function sendError($message, $code = 400) {
        http_response_code($code);
        echo json_encode([
            'success' => false,
            'error' => $message,
            'timestamp' => date('c')
        ]);
        exit;
    }
}

$api = new TodoAPI();
$api->handleRequest();
