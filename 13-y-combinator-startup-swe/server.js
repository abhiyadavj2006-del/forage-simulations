import express from 'express';
import Database from 'better-sqlite3';

const app = express();

app.use(express.json());

app.get('/', (req, res) => {
  return res.status(200).send({'message': 'SHIPTIVITY API. Read documentation to see API docs'});
});

// We are keeping one connection alive for the rest of the life application for simplicity
const db = new Database('./clients.db');

// Don't forget to close connection when server gets terminated
const closeDb = () => db.close();
process.on('SIGTERM', closeDb);
process.on('SIGINT', closeDb);

/**
 * Validate id input
 * @param {any} id
 */
const validateId = (id) => {
  if (Number.isNaN(id)) {
    return {
      valid: false,
      messageObj: {
      'message': 'Invalid id provided.',
      'long_message': 'Id can only be integer.',
      },
    };
  }
  const client = db.prepare('select * from clients where id = ? limit 1').get(id);
  if (!client) {
    return {
      valid: false,
      messageObj: {
      'message': 'Invalid id provided.',
      'long_message': 'Cannot find client with that id.',
      },
    };
  }
  return {
    valid: true,
  };
}

/**
 * Validate priority input
 * @param {any} priority
 */
const validatePriority = (priority) => {
  if (Number.isNaN(priority)) {
    return {
      valid: false,
      messageObj: {
      'message': 'Invalid priority provided.',
      'long_message': 'Priority can only be positive integer.',
      },
    };
  }
  return {
    valid: true,
  }
}

/**
 * Get all of the clients. Optional filter 'status'
 * GET /api/v1/clients?status={status} - list all clients, optional parameter status: 'backlog' | 'in-progress' | 'complete'
 */
app.get('/api/v1/clients', (req, res) => {
  const status = req.query.status;
  if (status) {
    // status can only be either 'backlog' | 'in-progress' | 'complete'
    if (status !== 'backlog' && status !== 'in-progress' && status !== 'complete') {
      return res.status(400).send({
        'message': 'Invalid status provided.',
        'long_message': 'Status can only be one of the following: [backlog | in-progress | complete].',
      });
    }
    const clients = db.prepare('select * from clients where status = ?').all(status);
    return res.status(200).send(clients);
  }
  const statement = db.prepare('select * from clients');
  const clients = statement.all();
  return res.status(200).send(clients);
});

/**
 * Get a client based on the id provided.
 * GET /api/v1/clients/{client_id} - get client by id
 */
app.get('/api/v1/clients/:id', (req, res) => {
  const id = parseInt(req.params.id , 10);
  const { valid, messageObj } = validateId(id);
  if (!valid) {
    res.status(400).send(messageObj);
  }
  return res.status(200).send(db.prepare('select * from clients where id = ?').get(id));
});

/**
 * Update client information based on the parameters provided.
 * When status is provided, the client status will be changed
 * When priority is provided, the client priority will be changed with the rest of the clients accordingly
 * Note that priority = 1 means it has the highest priority (should be on top of the swimlane).
 * No client on the same status should not have the same priority.
 * This API should return list of clients on success
 *
 * PUT /api/v1/clients/{client_id} - change the status of a client
 *    Data:
 *      status (optional): 'backlog' | 'in-progress' | 'complete',
 *      priority (optional): integer,
 *
 */
app.put('/api/v1/clients/:id', (req, res) => {
  const id = parseInt(req.params.id , 10);
  const { valid, messageObj } = validateId(id);
  if (!valid) {
    return res.status(400).send(messageObj);
  }

  let { status, priority } = req.body;
  let clients = db.prepare('select * from clients').all();
  const client = clients.find(client => client.id === id);

  /* ---------- Update code below ----------*/

  // Validate the optional status and priority inputs.
  if (status !== undefined && status !== 'backlog' && status !== 'in-progress' && status !== 'complete') {
    return res.status(400).send({
      'message': 'Invalid status provided.',
      'long_message': 'Status can only be one of the following: [backlog | in-progress | complete].',
    });
  }
  if (priority !== undefined) {
    priority = parseInt(priority, 10);
    const { valid: priorityValid, messageObj: priorityMessage } = validatePriority(priority);
    if (!priorityValid || priority < 1) {
      return res.status(400).send(priorityMessage || {
        'message': 'Invalid priority provided.',
        'long_message': 'Priority can only be positive integer.',
      });
    }
  }

  const oldStatus = client.status;
  const oldPriority = client.priority;
  const newStatus = status !== undefined ? status : oldStatus;

  // Nothing to change: same status and no priority given.
  if (newStatus === oldStatus && priority === undefined) {
    return res.status(200).send(clients);
  }

  // Move the client and reorder both swimlanes, atomically.
  // Priority 1 is the top of a swimlane; no two clients in the same
  // status share a priority, so the lists stay gapless (1..n).
  const updateClient = db.transaction(() => {
    // 1. Take the client out of its old swimlane, closing the gap
    //    left behind (clients below it move up one spot).
    db.prepare('update clients set priority = priority - 1 where status = ? and priority > ?')
      .run(oldStatus, oldPriority);

    // 2. Work out where the client lands in the new swimlane.
    const targetClients = db.prepare('select * from clients where status = ? and id != ? order by priority asc')
      .all(newStatus, id);
    let newPriority;
    if (priority === undefined) {
      // No priority given: lowest priority (biggest number) in the
      // new swimlane, i.e. the bottom of the column.
      newPriority = targetClients.length + 1;
    } else {
      // Clamp the requested priority into the valid range, then make
      // room by shifting the clients at or below it down one spot.
      newPriority = Math.max(1, Math.min(priority, targetClients.length + 1));
      db.prepare('update clients set priority = priority + 1 where status = ? and id != ? and priority >= ?')
        .run(newStatus, id, newPriority);
    }

    // 3. Place the client at its new status and priority.
    db.prepare('update clients set status = ?, priority = ? where id = ?')
      .run(newStatus, newPriority, id);
  });
  updateClient();

  clients = db.prepare('select * from clients').all();

  return res.status(200).send(clients);
});

app.listen(3001);
console.log('app running on port ', 3001);
