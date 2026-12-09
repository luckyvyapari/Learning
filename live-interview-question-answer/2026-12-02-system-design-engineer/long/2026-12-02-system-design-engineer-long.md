# System Design Interview: Study Guide

## Main Question

Tags: system-design, php-laravel, caching-queues-search, node-backend-api, devops-cloud

> **Design a task orchestration system.**
> The user (UI or API) should see a simple, quick flow. Behind it, many slow steps run across many microservices and serverless functions. The system must handle different workflows with branches, for example an e-commerce checkout (reserve inventory, reserve payment, charge) or a media pipeline (transcode video, compress images, update metadata, push to CDN).

**What it means (easy):** You click one button and get "we got your request" at once. Behind the scenes, many steps must run in the right order, and the system must never lose track of any job.

**Short answer (say this first):**
"The client sends a request. I save a job with a unique ID, put the work on a queue, and reply `202 Accepted` with that ID right away. Workers run the steps one by one and update the job state. The client checks the result with `GET /jobs/{id}`."

**The picture to remember (a restaurant):**
- Order counter = **API Gateway + Workflow Service**
- Token number you get = **`jobId`**
- Ticket rail = **Queue**
- Cooks = **Workers**
- Status board = **DB (truth) + Redis (fast copy)**
- You look at the board with your token = **`GET /jobs/{jobId}`**

```
Client
  | POST /checkout  (+ Idempotency-Key)
  v
API Gateway   (auth, rate limit, validate, route)
  v
Workflow Service
  1. check Idempotency-Key in Redis
  2. ONE DB transaction: save job (PENDING) + outbox message
  3. reply 202 + jobId
  v
Outbox relay --> Queue (Kafka / SQS, one topic per workflow)
                   v
                 Workers (containers or serverless)
                   - read the step list
                   - call the microservice (with jobId)
                   - save state in DB, refresh Redis
                   - publish next step, or undo on failure

Client polls:  GET /jobs/{jobId}  -->  Redis (hit) or DB (miss)
```

---

## The Diagram in Laravel + AWS Words (read this first)

If you know Laravel, you already know most of this design. Each box is something you have used.

| Box in the diagram | Laravel word | AWS word |
|---|---|---|
| Client | Browser or mobile app | - |
| API Gateway | Nginx + middleware (`auth`, `throttle`, validation) | API Gateway |
| Workflow Service | A Controller + a Service class | A server on EC2 or ECS |
| Redis | `Cache::get / Cache::put` (Redis driver) | ElastiCache |
| DB | MySQL with `DB::transaction()` | RDS |
| Queue | `dispatch(new Job)` with the Redis or SQS driver | SQS (or Kafka) |
| Workers | `php artisan queue:work` or Horizon | EC2/ECS containers, or Lambda |
| Outbox relay | A scheduled command that dispatches pending rows | Lambda on a schedule |
| Poll `GET /jobs/{id}` | A normal GET route that reads the status | API Gateway + server |

The table structure (migrations) is at the **bottom of this file**. Read the tables once, then the code below is easy to follow.

### Step by step, as a Laravel developer

**Step 1. Request comes in.** `POST /checkout`. Middleware runs first: is the user logged in, are they sending too many requests, is the data valid. This is the **API Gateway** job.

**Step 2. Check for a repeat.** The client sends a header `Idempotency-Key: abc123` (a random string it made). We look in `workflow_jobs` for a row with that key. If it exists, return the old `jobId`. This stops a double click from creating two checkouts. A `unique` index on the column makes this safe even if two requests arrive at the same millisecond.

**Step 3. Save the job inside a DB transaction.**

A **DB transaction** means **all or nothing**. Everything inside `DB::transaction(function () { ... })` is saved together. If anything throws an error inside, Laravel rolls back and nothing is saved.

Inside the transaction we write:
1. One row in `workflow_jobs` (`status = PENDING`).
2. One row per step in `workflow_job_steps` (copied from the recipe in `workflow_steps`).
3. One row in `outbox` that says "please queue the first step".

Why a transaction?
- **Without it:** the job row saves, then the server crashes before the outbox row saves. The job exists but nobody ever queues it. The user waits forever.
- **With it:** a crash rolls back all of it. The client retries with the same `Idempotency-Key`, and it works the second time.

Two rules:
- Put only **database writes** inside the transaction.
- Never call another service (payment, inventory) inside it. That call is slow and cannot be rolled back.

This is the whole **outbox** idea: the "to do" message is saved in the same transaction as the job, so you never save a job and forget to queue it.

#### What is the `outbox` row? Is it a table?

**Yes, `outbox` is a normal database table.** It is a "to do list" for the queue. Each row means "this step still needs to be put on the queue".

Why not just call `RunStep::dispatch()` inside the controller? Because the queue (Redis or SQS) is **not part of the DB transaction**. Two things can go wrong:
- Dispatch first, then the DB save fails: the queue has a job that has no row in the DB.
- Save first, then the server crashes before dispatch: the DB has a job that was never queued.

You cannot make the DB and the queue save together. So we save the "to do" message **in the DB** (inside the transaction, where it is safe), and a second small process moves it to the queue afterwards.

**The table (4 useful columns):**

| id | workflow_job_id | step_name | sent_at |
|---|---|---|---|
| 1 | 9f1c... | reserveInventory | `NULL` (not queued yet) |

**Life of one outbox row:**

1. **Created** inside the transaction with the job. `sent_at = NULL`.
2. **Picked up** by a scheduled command (every minute, or every few seconds) that finds rows where `sent_at IS NULL`.
3. **Dispatched** to the queue: `RunStep::dispatch($jobId, $stepName)`.
4. **Marked done:** `sent_at = now()`.

If the server crashes at any point, the row is still in the table with `sent_at = NULL`, so the next run of the command sends it. Nothing is lost.

```php
// Inside the transaction (Step 3)
DB::transaction(function () use ($job, $firstStep) {
    // ... save workflow_jobs and workflow_job_steps rows ...
    Outbox::create([
        'workflow_job_id' => $job->id,
        'step_name'       => $firstStep->name,    // sent_at stays NULL
    ]);
});

// Later, in the scheduled command (Step 5)
Outbox::whereNull('sent_at')->each(function ($row) {
    RunStep::dispatch($row->workflow_job_id, $row->step_name);
    $row->update(['sent_at' => now()]);
});
```

Small catch: if the server dies after `dispatch()` but before `update()`, the message is sent **twice**. This is fine, because the worker skips any step that is already `SUCCEEDED`. (Delivering twice is safe, losing a message is not.)

The migration for this table is at the bottom of this file (table 4).

**Step 4. Reply at once.** Return `202 Accepted` and `{ "jobId": "..." }`. The user does not wait for the real work.

**Step 5. Put it on the queue.** A small scheduled command reads unsent `outbox` rows and calls `RunStep::dispatch(...)`, then marks the row as sent.

**Step 6. A worker runs one step.** `php artisan queue:work` picks the job. It calls the other service, saves the result on the step row, and dispatches the next step.

**Step 7. If a step fails.** See the next section. The answer depends on whether the step is mandatory or optional.

**Step 8. The user checks the result.** The page calls `GET /jobs/{jobId}` every few seconds. The controller reads the status from the DB (or from Redis if you cache it). This is called **polling**.

### Why not just do it all inside the controller?

If the controller called inventory, then payment, then the order service, the user would wait many seconds. If the server crashed in the middle, you would not know which step finished. With a job row plus a queue, the user gets an answer in milliseconds, and every step is saved, so it can be retried or undone.

---

## What Happens When a Step Fails?

Not every step is equal. Each step in `workflow_steps` has a flag **`required`**.

| Kind | Examples | If it fails |
|---|---|---|
| **Mandatory** (`required = true`) | reserve stock, reserve payment, charge the card | Stop the job and **undo** the earlier steps |
| **Optional** (`required = false`) | send confirmation email, update analytics, push to CDN | Keep going, **retry later**, tell the admin if it keeps failing |

### The flow

1. **Retry first.** Most failures are temporary (network blip, timeout). Laravel retries 3 times, waiting longer each time (10 seconds, 1 minute, 5 minutes).
2. **Still failing and the step is mandatory:**
   - Stop. Do not run later steps.
   - Run the **undo** action of every step that already succeeded, **in reverse order** (refund the charge, then release the stock). This is called **compensation**, and the whole pattern is a **saga**.
   - Job status becomes `COMPENSATED`. The user sees "failed, nothing was charged".
   - If an undo itself fails, the job becomes **`NEEDS_ATTENTION`** and the admin gets an alert. A human must fix it.
3. **Still failing and the step is optional:**
   - Mark the step `FAILED`, but **continue** with the rest of the job.
   - The job finishes as **`SUCCEEDED_WITH_WARNINGS`**. The user's order still went through.
   - A scheduled command retries the failed step later (after 10 minutes, then 20, then 30...). Each try is a "round".
   - After 5 failed rounds, stop retrying and alert the admin.

### Example: checkout

| # | Step | Mandatory? | Undo action |
|---|---|---|---|
| 1 | reserveInventory | Yes | releaseInventory |
| 2 | reservePayment | Yes | cancelHold |
| 3 | charge | Yes | refund |
| 4 | sendEmail | No | (none) |
| 5 | updateAnalytics | No | (none) |

- `charge` fails after 3 tries: run `cancelHold`, then `releaseInventory`. Job = `COMPENSATED`.
- `sendEmail` fails after 3 tries: the order is fine. Job = `SUCCEEDED_WITH_WARNINGS`. Retry the email in 10 minutes.
- `refund` also fails while undoing: job = `NEEDS_ATTENTION`, alert the admin. Money is involved, so a human checks.

**Ordering tip:** put mandatory steps first and optional steps last. Among mandatory steps, put the hardest-to-undo step (the charge) as late as possible. Releasing stock is easy. Refunding is harder. A step that cannot be undone (an email already sent) should be optional and last.

### How does the admin know?

1. **A page in the admin panel.** List `workflow_jobs` where status is `NEEDS_ATTENTION` or `SUCCEEDED_WITH_WARNINGS`. Show the failed step and its `last_error`. Add a **Retry** button. (Filament or any admin panel works.)
2. **An alert.** When a job reaches `NEEDS_ATTENTION`, or an optional step runs out of rounds, send a Slack or email notification with the `jobId` and the error.
3. **Horizon and `failed_jobs`.** Laravel keeps failed queue jobs in its own `failed_jobs` table. Horizon shows them, and `php artisan queue:retry all` retries them.
4. **AWS alarms.** If you use SQS, set a **dead-letter queue** (messages that failed too many times go there) and a CloudWatch alarm when it is not empty. For Lambda, alarm on the error count.
5. **A daily summary** command that emails the count of jobs per status.

### Status words

| Status | Meaning |
|---|---|
| `PENDING` | Saved, waiting for a worker |
| `RUNNING` | A step is running |
| `SUCCEEDED` | Everything worked |
| `SUCCEEDED_WITH_WARNINGS` | Mandatory steps worked, an optional step failed (retrying) |
| `COMPENSATING` | A mandatory step failed, undoing earlier steps |
| `COMPENSATED` | Undone cleanly. Nothing is left half done |
| `NEEDS_ATTENTION` | Automatic recovery failed. A human must act |

### The code (clean version)

```php
// app/Enums/JobStatus.php
enum JobStatus: string
{
    case Pending = 'PENDING';
    case Running = 'RUNNING';
    case Succeeded = 'SUCCEEDED';
    case SucceededWithWarnings = 'SUCCEEDED_WITH_WARNINGS';
    case Compensating = 'COMPENSATING';
    case Compensated = 'COMPENSATED';
    case NeedsAttention = 'NEEDS_ATTENTION';
}

// app/Enums/StepStatus.php
enum StepStatus: string
{
    case Pending = 'PENDING';
    case Running = 'RUNNING';
    case Succeeded = 'SUCCEEDED';
    case Failed = 'FAILED';
    case Compensated = 'COMPENSATED';
}
```

```php
// routes/api.php
Route::middleware(['auth:sanctum', 'throttle:60,1'])->group(function () {
    Route::post('/checkout', [CheckoutController::class, 'start']);
    Route::get('/jobs/{id}', [JobController::class, 'show']);
});
```

```php
// app/Http/Controllers/CheckoutController.php  (thin: only HTTP stuff)
class CheckoutController extends Controller
{
    public function start(Request $request, WorkflowStarter $starter)
    {
        $request->validate(['cart_id' => 'required|integer']);
        $key = $request->header('Idempotency-Key');
        abort_unless($key, 400, 'Idempotency-Key required');

        $job = $starter->start('checkout', $request->all(), $key);

        return response()->json(['jobId' => $job->id], 202)
                         ->header('Location', "/jobs/{$job->id}");
    }
}
```

```php
// app/Services/WorkflowStarter.php  (Step 2 + Step 3)
class WorkflowStarter
{
    public function start(string $type, array $input, string $key): WorkflowJob
    {
        // Step 2: repeat request? return the same job
        if ($existing = WorkflowJob::where('idempotency_key', $key)->first()) {
            return $existing;
        }

        // Step 3: all or nothing
        return DB::transaction(function () use ($type, $input, $key) {
            $job = WorkflowJob::create([
                'type' => $type,
                'user_id' => auth()->id(),
                'idempotency_key' => $key,
                'request_hash' => hash('sha256', json_encode($input)),
                'input' => $input,
                'status' => JobStatus::Pending,
            ]);

            $steps = WorkflowStep::where('workflow_type', $type)->orderBy('position')->get();

            foreach ($steps as $s) {   // copy the recipe, so later recipe changes don't affect this job
                $job->steps()->create([
                    'position' => $s->position, 'name' => $s->name, 'service' => $s->service,
                    'required' => $s->required, 'compensate_action' => $s->compensate_action,
                ]);
            }

            Outbox::create(['workflow_job_id' => $job->id, 'step_name' => $steps->first()->name]);

            return $job;
        });
    }
}
```

```php
// app/Console/Commands/SendOutbox.php  (Step 5, scheduled every minute)
public function handle()
{
    Outbox::whereNull('sent_at')->each(function ($row) {
        RunStep::dispatch($row->workflow_job_id, $row->step_name);
        $row->update(['sent_at' => now()]);
    });
}
```

```php
// app/Jobs/RunStep.php  (Step 6 + Step 7)
class RunStep implements ShouldQueue
{
    use Queueable;

    public int $tries = 3;
    public array $backoff = [10, 60, 300];   // wait 10s, 1m, 5m between tries

    public function __construct(public string $jobId, public string $stepName) {}

    public function handle(StepRunner $runner): void
    {
        $step = $this->step();
        if ($step->status === StepStatus::Succeeded) return;     // already done, safe if delivered twice

        $step->job->update(['status' => JobStatus::Running]);
        $step->update(['status' => StepStatus::Running, 'attempts' => $step->attempts + 1, 'started_at' => now()]);

        $output = $runner->call($step);      // calls the other service; sends job id + step name as idempotency key

        $step->update(['status' => StepStatus::Succeeded, 'output' => $output, 'finished_at' => now()]);
        $this->runNext($step);
    }

    // Laravel calls this after all tries are used up
    public function failed(Throwable $e): void
    {
        $step = $this->step();
        $step->update(['status' => StepStatus::Failed, 'last_error' => $e->getMessage()]);

        if ($step->required) {
            app(WorkflowUndo::class)->run($step->job);            // mandatory: undo earlier steps
            return;
        }

        // optional: keep going, retry later
        $rounds = $step->retry_rounds + 1;
        $step->update([
            'retry_rounds' => $rounds,
            'next_retry_at' => $rounds < 5 ? now()->addMinutes(10 * $rounds) : null,
        ]);

        if ($rounds >= 5) {
            AdminAlert::send("Optional step {$step->name} failed 5 rounds", $step->workflow_job_id);
        }

        $this->runNext($step);
    }

    private function runNext(WorkflowJobStep $step): void
    {
        $next = $step->job->steps()->where('status', StepStatus::Pending)->orderBy('position')->first();

        $next ? RunStep::dispatch($step->workflow_job_id, $next->name)
              : $step->job->finish();     // no pending steps left: set final status
    }

    private function step(): WorkflowJobStep
    {
        return WorkflowJobStep::where('workflow_job_id', $this->jobId)->where('name', $this->stepName)->firstOrFail();
    }
}
```

```php
// app/Models/WorkflowJob.php
public function finish(): void
{
    $hasWarnings = $this->steps()->where('required', false)->where('status', StepStatus::Failed)->exists();

    $this->update([
        'status' => $hasWarnings ? JobStatus::SucceededWithWarnings : JobStatus::Succeeded,
        'finished_at' => now(),
    ]);
}
```

```php
// app/Services/WorkflowUndo.php  (undo earlier steps, newest first)
class WorkflowUndo
{
    public function run(WorkflowJob $job): void
    {
        $job->update(['status' => JobStatus::Compensating]);

        $done = $job->steps()
            ->where('status', StepStatus::Succeeded)
            ->whereNotNull('compensate_action')
            ->orderByDesc('position')
            ->get();

        foreach ($done as $step) {
            try {
                app(StepRunner::class)->undo($step);
                $step->update(['status' => StepStatus::Compensated]);
            } catch (Throwable $e) {
                $job->update(['status' => JobStatus::NeedsAttention, 'error' => $e->getMessage()]);
                AdminAlert::send("Undo of {$step->name} failed", $job->id);
                return;                                          // stop. A human takes over.
            }
        }

        $job->update(['status' => JobStatus::Compensated, 'finished_at' => now()]);
    }
}
```

```php
// app/Console/Commands/RetryOptionalSteps.php  (scheduled every 10 minutes)
public function handle()
{
    WorkflowJobStep::where('status', StepStatus::Failed)
        ->where('required', false)
        ->whereNotNull('next_retry_at')
        ->where('next_retry_at', '<=', now())
        ->each(fn ($step) => RunStep::dispatch($step->workflow_job_id, $step->name));
}
```

```php
// app/Http/Controllers/JobController.php  (Step 8: status check)
public function show(string $id)
{
    $job = WorkflowJob::with('steps:id,workflow_job_id,name,status,last_error')->findOrFail($id);

    return response()->json([
        'status' => $job->status,
        'steps' => $job->steps,
        'error' => $job->error,
    ]);
}
```

```php
// Admin page query: what needs a human?
WorkflowJob::whereIn('status', [JobStatus::NeedsAttention, JobStatus::SucceededWithWarnings])
    ->latest()->paginate(50);

// Admin "Retry" button on a step
RunStep::dispatch($step->workflow_job_id, $step->name);
```

### AWS in the simplest words

- **API Gateway:** the front door. Checks login, limits traffic, sends each URL to the right place.
- **EC2 / ECS:** a computer or container where your app runs all the time.
- **Lambda:** a small function that runs only when something triggers it, and you pay per run. Good for short, spiky work.
- **SQS:** a managed queue. The same idea as the Laravel queue.
- **RDS:** a managed MySQL or Postgres database.
- **ElastiCache:** a managed Redis.

You do not need more than this to answer the interview question. Say what each box does, not how to configure it.

---

## All Cases Covered (System Design View)

A system design answer is not just the happy path. This section lists **what can go wrong at each point** and **how the design handles it**. In an interview, walk through these groups and the interviewer sees you have thought about the whole system.

### The system design checklist (use this order in an interview)

1. **Requirements:** functional, non-functional, and what is out of scope.
2. **Numbers:** requests per second, job size, how long jobs live (see "Capacity" below).
3. **API:** the endpoints (see "API list" below).
4. **Data model:** the tables (bottom of this file).
5. **High-level diagram:** the picture at the top.
6. **Deep dive:** pick the risky parts (idempotency, failures, scaling).
7. **Failure cases:** the tables below.
8. **Trade-offs:** why this choice and not another.

### API list

| Endpoint | Purpose |
|---|---|
| `POST /checkout` (header `Idempotency-Key`) | Start a job. Returns `202` + `jobId` |
| `GET /jobs/{id}` | Status of the job and each step |
| `POST /jobs/{id}/cancel` | User asks to stop the job |
| `POST /admin/jobs/{id}/retry` | Admin retries a stuck or failed job |

### Group A: Request level (the front door)

| Case | What goes wrong | How the design handles it |
|---|---|---|
| Double click or client retry | Two checkouts, double charge | `Idempotency-Key` with a unique index. Same key returns the same job |
| Same key, different body | A buggy client reuses a key for a new order | Store a hash of the input (`request_hash`). If the key matches but the hash differs, return `422` |
| Bad input | Garbage enters the system | Validate at the gateway or controller. Return `422`. No job is created |
| Not logged in, or reading someone else's job | Data leak | `auth` middleware, and `GET /jobs/{id}` filters by `user_id` (return `404`, not `403`) |
| Too many requests | One client floods the system | `throttle` middleware, return `429` with `Retry-After` |
| Sudden burst (10,000 at once) | DB and services overload | The controller only writes small rows and returns. The queue absorbs the rest |
| Client lost the `jobId` | Cannot check status | Re-send the same `POST` with the same key. It returns the same `jobId` |

### Group B: Saving and queueing

| Case | What goes wrong | How the design handles it |
|---|---|---|
| Crash after saving the job, before queueing | Job exists, never runs | Outbox row saved in the **same DB transaction** |
| Outbox command crashes after dispatch, before marking `sent_at` | The message is sent twice | Worker skips a step that is already `SUCCEEDED`, so a duplicate is harmless |
| Queue (Redis or SQS) is down | Cannot dispatch | Job stays `PENDING` and the outbox row stays unsent. The user still got `202`. The command sends it when the queue is back |
| Database is down | Cannot save anything | Return `503`. Nothing was created, so the client retries with the same key |
| Redis cache is down | Status reads slow | Fall back to the DB. Redis is only a speed-up, not the source of truth |

### Group C: Workers and steps

| Case | What goes wrong | How the design handles it |
|---|---|---|
| Worker crashes in the middle of a step | Step stuck as `RUNNING` | The queue releases the job after its timeout and retries it. The watchdog (below) catches any that stay stuck |
| Same message delivered twice (queues are "at least once") | A step runs twice | Check `status === SUCCEEDED` first, and send an idempotency key (`jobId + stepName`) to the other service |
| Two workers pick the same step | Double work | Run steps **one at a time per job** (dispatch the next step only after the previous one finishes), and use a unique index plus a conditional update |
| Other service is slow | Workers pile up | HTTP **timeout** (for example 10 seconds), retry with back-off, and a **circuit breaker** (stop calling a service that is clearly down) |
| Timeout, but the service actually did the work | Unknown outcome: did the charge happen? | The idempotency key makes the retry safe. Before an undo, ask the service for the real status. The reconciler checks later |
| Business error (card declined) vs temporary error (network) | Retrying a declined card is pointless | Split errors into **retryable** (retry) and **permanent** (fail the step at once, no retry) |
| A message that always crashes (poison message) | Retries forever, blocks the queue | After the max tries it goes to `failed_jobs` or the dead-letter queue, and the admin is alerted |
| Step runs out of order | Charge before stock is reserved | Steps have a `position`. The next step is dispatched only when the previous one is `SUCCEEDED` |
| Job stuck with no progress | Nobody notices | **Watchdog** command (below) finds jobs with no progress for 30 minutes |

### Group D: Business cases

| Case | What goes wrong | How the design handles it |
|---|---|---|
| Two users buy the last item | Oversell | The **inventory service** reserves atomically: `UPDATE stock SET qty = qty - 1 WHERE id = ? AND qty > 0`. If 0 rows change, the step fails (permanent). The orchestrator does not do this itself |
| Reservation is never released (job died) | Stock locked forever | Reservations have an **expiry time** (for example 15 minutes) |
| User cancels | Job still runs | `POST /jobs/{id}/cancel` sets `cancel_requested`. Each step checks it before running. If the charge already happened, run the undo steps |
| Charge worked, a later mandatory step failed | Customer charged for nothing | Undo in reverse: refund, then release stock |
| An undo step fails | Half-undone state | Status `NEEDS_ATTENTION`, alert the admin |
| Optional step never works | Silent failure | 5 retry rounds, then an alert |

### Group E: The client side

| Case | What goes wrong | How the design handles it |
|---|---|---|
| Client never polls | Nobody reads the result | The job finishes anyway. Optionally send an email or webhook at the end |
| Client polls too often | Wasted load | Send `Retry-After`, cache the status for a few seconds, throttle `GET` |
| Client polls a very old job | Data was archived | Return `410 Gone` or the archived summary |

### Group F: Operations and growth

| Case | What goes wrong | How the design handles it |
|---|---|---|
| Deploy while jobs are running | Half-run jobs break | `php artisan queue:restart` is graceful (finishes the current job). The steps are copied into `workflow_job_steps`, so a recipe change does not affect running jobs |
| Recipe is changed | Old jobs behave differently | Each job keeps its own copy of the steps (and a version number) |
| Tables grow without limit | DB slows, storage cost | Delete or archive finished jobs after 30 to 90 days. Partition by month for very large volumes |
| One workflow floods the queue | Others starve | Separate queues per workflow type (`checkout`, `media`), priorities, and per-user limits |
| No one sees problems | Silent failures | Log with `jobId` on every line. Metrics: queue depth, age of the oldest job, failure rate. Alarms on all three |
| Sensitive data (cards, personal info) | Leak in logs or DB | Never log payloads. Encrypt sensitive columns. Pass tokens, not card numbers |
| One server or zone fails | Outage | Multi-AZ database (RDS), managed queue (SQS), several app servers behind a load balancer, stateless workers |

### Code for the cases above

**Same key, different body (Group A)**

```php
// in WorkflowStarter::start()
$hash = hash('sha256', json_encode($input));
$existing = WorkflowJob::where('idempotency_key', $key)->first();

if ($existing) {
    abort_if($existing->request_hash !== $hash, 422, 'Idempotency-Key was used with a different request');
    return $existing;
}
```

**Only the owner can read a job (Group A)**

```php
public function show(Request $request, string $id)
{
    $job = WorkflowJob::where('user_id', $request->user()->id)->findOrFail($id);   // other users get 404
    // ...
}
```

**Retryable vs permanent errors (Group C)**

```php
// app/Exceptions/PermanentStepFailure.php   (e.g. card declined, out of stock)
class PermanentStepFailure extends Exception {}

// in RunStep::handle()
try {
    $output = $runner->call($step);
} catch (PermanentStepFailure $e) {
    $this->fail($e);        // no more retries: goes straight to failed()
    return;
}
// any other exception (timeout, 500) is thrown normally, so Laravel retries with backoff
```

**Cancel (Group D)**

```php
// POST /jobs/{id}/cancel
public function cancel(string $id)
{
    $job = WorkflowJob::where('user_id', auth()->id())->findOrFail($id);
    abort_if($job->isFinished(), 409, 'Job already finished');
    $job->update(['cancel_requested' => true]);
    return response()->json(['status' => 'cancel requested'], 202);
}

// at the top of RunStep::handle()
if ($step->job->cancel_requested) {
    app(WorkflowUndo::class)->run($step->job);   // undo what already succeeded
    return;
}
```

**Watchdog for stuck jobs (Group C), scheduled every 5 minutes**

```php
public function handle()
{
    // a step that has been RUNNING for more than 30 minutes
    WorkflowJobStep::where('status', StepStatus::Running)
        ->where('started_at', '<', now()->subMinutes(30))
        ->each(function ($step) {
            if ($step->attempts < 5) {
                RunStep::dispatch($step->workflow_job_id, $step->name);     // try again
            } else {
                $step->job->update(['status' => JobStatus::NeedsAttention]);
                AdminAlert::send("Step {$step->name} stuck", $step->workflow_job_id);
            }
        });

    // a job that is PENDING for more than 10 minutes (outbox never delivered?)
    WorkflowJob::where('status', JobStatus::Pending)
        ->where('created_at', '<', now()->subMinutes(10))
        ->each(fn ($job) => AdminAlert::send('Job never started', $job->id));
}
```

**Clean up old jobs (Group F), scheduled daily**

```php
WorkflowJob::whereIn('status', [JobStatus::Succeeded, JobStatus::Compensated])
    ->where('finished_at', '<', now()->subDays(90))
    ->delete();   // steps and outbox rows go too (cascadeOnDelete)
```

### Capacity example (say the numbers out loud)

Assume **100 new jobs per second**, 5 steps per job, each step takes about 2 seconds.

- **Jobs per day:** 100 x 86,400 = about 8.6 million.
- **Storage:** about 7 KB per job (1 job row + 5 step rows) means about 60 GB per day. Keep 30 days hot (1.8 TB), then archive. This is why cleanup and partitioning matter.
- **Worker slots needed:** each job needs 5 x 2 = 10 seconds of work. 100 jobs per second x 10 seconds = **1,000 workers running at once**. Scale by adding workers and queue partitions.
- **Status reads:** if each client polls every 3 seconds for 30 seconds, that is 10 polls per job, so about **1,000 reads per second**. Redis or a read replica handles this easily, while a single primary DB would feel it.
- **Write load on the DB:** about 100 job inserts plus 500 step updates per second. A single primary Postgres or MySQL handles this. Beyond about 10 times this, shard by `jobId`.

### Trade-offs (why this choice and not another)

| Choice | Why | The other option and when it wins |
|---|---|---|
| **Orchestration** (one coordinator runs the steps) | One place shows the whole flow, easy to debug and to undo | **Choreography** (services react to each other's events) is looser, but hard to see or undo. Better for very simple, independent flows |
| **Polling** for the result | Simple, works behind any firewall | **Webhooks / WebSocket** when the client needs instant push |
| **Outbox** for queueing | Never loses a message | Publish directly to the queue: simpler, but a crash between save and publish loses the job |
| **SQL** for job state | Transactions, joins, easy admin queries | NoSQL (DynamoDB) when volume is huge and queries are simple |
| **Own workflow code** (what this file builds) | Full control, learning value, fits a Laravel app | **Temporal** or **AWS Step Functions**: built-in retries, undo, history. Use them when workflows get long, complex or business-critical |
| **SQS or Redis queue** | Simple and managed | **Kafka** when you need replay, huge throughput, or many consumers per event |
| **Save step state in the DB** | Survives any crash | Keep state only in the queue: faster, but you lose the history and admin view |

### What this design does NOT cover (say this to show you know the limits)

- **Exactly-once execution** does not exist across services. We get **at-least-once delivery plus idempotent steps**, which has the same effect.
- **Very long workflows** (days, waiting for a human) need a real workflow engine such as Temporal or Step Functions.
- **Cross-region failover** needs extra design (replicated DB, global queue).

---

## Cross Questions

Each cross question has two parts:
- **What it means:** the question explained in easy words.
- **Answer:** the explanation (easy first, then technical).

---

### Cross Question 1: How do you manage the state of async workflows? What is "state management"?

**What it means:** Each job has many steps and runs in the background. Where do you remember "which step is this job on, and did it work"?

**Answer (easy):** Every job has a card. After each step, a worker updates the card. If a worker crashes, another one reads the card and continues.

**Answer (technical):** Keep a **state machine** per job in the DB, not in worker memory.
```
workflow_jobs(id, type, status, idempotency_key, input, result, error, ...)
workflow_job_steps(workflow_job_id, position, name, required, status, attempts, ...)
status: PENDING -> RUNNING -> SUCCEEDED | SUCCEEDED_WITH_WARNINGS | COMPENSATING | COMPENSATED | NEEDS_ATTENTION
(full tables at the bottom of this file)
```
State has 3 parts:
- **Progress:** current step and finished steps.
- **Data:** outputs of earlier steps (for example `reservationId`, needed by the charge step).
- **Outcome:** success or failure, retries left, error reason.

Use a conditional update (`WHERE status='RUNNING' AND current_step='charge'`) so two workers never run the same step twice.

---

### Cross Question 2: What are your minimum requirements? Can you draw it?

**What it means:** Before building, say what the system must do and how well. Then show a diagram.

**Answer (easy):** First list the "must do" things. Then list the "must be good at" things. Then draw boxes and arrows.

**Answer (technical):**
- **Functional:**
  - Start a workflow of a given type with input data.
  - Run steps in order, with branches (if/else).
  - Retry failed steps.
  - Undo earlier steps when a later one fails.
  - Get the status and result of any job.
- **Non-functional:**
  - High availability.
  - Durability (no job is lost).
  - Scales for bursts.
  - Fast first reply (only the acknowledgement).
  - Observability (logs and traces by `jobId`).
- **Diagram:** Client, Gateway, Workflow Service, DB + Redis, Queue, Workers, Microservices (see the picture at the top).

---

### Cross Question 3: Isn't idempotency already part of REST? Why list it as a requirement?

**What it means:** "Idempotent" = doing the same request many times gives the same result as doing it once. The question asks: if REST already has this, why mention it?

**Answer (easy):** Pressing "Pay" twice must not charge twice. Some REST calls are safe to repeat by design. Creating something (POST) is not.

**How is REST part of idempotency? (the link, step by step)**

1. **HTTP has rules.** The HTTP standard (RFC 9110) gives every method a meaning and a promise. Two of the promises are "safe" (does not change data) and "idempotent" (repeating gives the same end result).
2. **Those rules are the "REST part".** When people say "REST is idempotent", they mean: `GET`, `PUT` and `DELETE` are **defined** to be idempotent, so clients, browsers, proxies and load balancers can **retry them automatically** after a timeout, without asking anyone.
3. **It is a promise, not magic.** HTTP cannot enforce it. **You** must write the code so the promise is true. HTTP only tells everyone what to expect.

**Same request, repeated, in Laravel:**

```php
// PUT /users/42  {"name": "Ravi"}   -> idempotent, you made it so
Route::put('/users/{user}', function (Request $r, User $user) {
    $user->update(['name' => $r->name]);   // 1 time or 5 times: name is "Ravi"
});

// DELETE /users/42   -> idempotent
Route::delete('/users/{user}', fn (User $user) => $user->delete());
// 1st call: deleted (204). 2nd call: already gone (404). End state is the same: user 42 does not exist.

// POST /checkout   -> NOT idempotent by default
Route::post('/checkout', function (Request $r) {
    Order::create([...]);       // 1 time = 1 order. 5 times = 5 orders. 5 charges.
});
```

**A broken PUT:** if you write `PUT /counter` as `$counter->increment('value')`, repeating it changes the result every time. It is a `PUT`, but it is **not** idempotent, because you broke the promise. REST gave the rule, your code did not follow it.

**Why `POST` is the problem:** the HTTP rules say `POST` means "create or do something, no promise about repeats". So a retry after a timeout is dangerous: the client does not know if the first call worked. For a `POST` you must add idempotency yourself (the `Idempotency-Key` header).

| Method | HTTP promises idempotent? | Retry safely after a timeout? |
|---|---|---|
| GET | Yes | Yes |
| PUT | Yes | Yes (if your code follows the rule) |
| DELETE | Yes | Yes (if your code follows the rule) |
| POST | **No** | **No**, unless you add an idempotency key |

So the reason to list it as a requirement: our main call (`POST /checkout`) is exactly the one method where REST gives **no** protection.

**Answer (technical):** The claim is only partly right.
- **GET, PUT, DELETE** are idempotent by the HTTP spec.
- **POST is not.** "Start a checkout" is a POST, so a client retry after a timeout can create two jobs.
- Fix: an **`Idempotency-Key`** header. The server stores `key -> jobId` in Redis (TTL 24h, `SET key value NX`). The same key again returns the same job and does not run twice.

It is not about REST vs RPC. It is about whether the operation can safely repeat.

```js
app.post('/checkout', async (req, res) => {
  const key = req.get('Idempotency-Key');
  if (!key) return res.status(400).json({ error: 'Idempotency-Key required' });

  const existing = await redis.get(`idem:${key}`);
  if (existing) return res.status(202).json({ jobId: existing });   // repeat -> same job

  const jobId = crypto.randomUUID();
  const claimed = await redis.set(`idem:${key}`, jobId, 'NX', 'EX', 86400);
  if (!claimed) return res.status(202).json({ jobId: await redis.get(`idem:${key}`) });

  await createJobAndOutbox(jobId, 'checkout', req.body);            // one DB transaction
  res.status(202).location(`/jobs/${jobId}`).json({ jobId });
});
```

---

### Cross Question 4: Do you have a number in mind for scalability?

**What it means:** "Scalable" alone says nothing. How big is "big"?

**Answer (easy):** Give a number, even a guess, and say you will confirm it.

**Answer (technical):** Example: "About 1,000 requests per second normally, bursts of 10,000. A job takes seconds to minutes. Status reads are about 10 times the writes." The numbers drive the design: queue to absorb bursts, Redis for read-heavy polling, partitions for throughput.

---

### Cross Question 5: Why is caching related to idempotency?

**What it means:** The two ideas were mixed up. Are they connected?

**Answer (easy):** Not really. Idempotency = safe to repeat. Caching = faster answers.

**Answer (technical):** Idempotency is about correctness. Caching is about speed. The only link is that Redis can store both idempotency keys and cached status. Keep them separate in your explanation.

---

### Cross Question 6: Walk through one workflow from start to end.

**What it means:** Show how all the parts work together on one example.

**Answer (easy):** Follow one checkout from the click to the finish, step by step.

**Answer (technical):**
1. `POST /checkout` reaches the gateway: auth, rate limit and schema check.
2. Workflow Service saves the job as `PENDING` plus an outbox row in one transaction, then returns `202 {jobId}`.
3. The relay publishes `{jobId, step: reserveInventory}` to the `checkout` topic.
4. A worker consumes it, calls the Inventory service with `jobId` as idempotency key, saves the result, and publishes the next step `reservePayment`.
5. Then `charge`, then `confirm`. Status becomes `SUCCEEDED`.
6. If `charge` fails after retries: run the undo steps (release inventory, cancel the payment hold). Status becomes `COMPENSATED`.
7. The client polls `GET /jobs/{jobId}` all the time.

---

### Cross Question 7: How does the system pick the right workflow (media vs payment)?

**What it means:** Many workflow types sit behind one API. How does a request reach the correct one?

**Answer (easy):** Like phone extensions: dial 1 for payments, 2 for media.

**Answer (technical):** Two ways, and you can combine them:
- **By route:** `/checkout` and `/media` go to different handlers. The gateway routes. Easy to secure per route.
- **By payload:** one endpoint `POST /workflows` with `{ "type": "media.transcode", ... }`. The Workflow Service looks up the definition for `type`.

The gateway routes, and the Workflow Service resolves the definition.

---

### Cross Question 8: How does the service know the steps? Hardcoded or configurable?

**What it means:** Where is the list of steps for each workflow stored?

**Answer (easy):** A recipe card in a drawer, not cooking from memory. You can change a recipe without retraining the cooks.

**Answer (technical):** **Configurable and versioned.**
```json
{ "type": "checkout", "version": 3,
  "steps": [
    {"name": "reserveInventory", "service": "inventory", "retries": 3, "compensate": "releaseInventory"},
    {"name": "reservePayment",   "service": "payments",  "retries": 3, "compensate": "cancelHold"},
    {"name": "charge",           "service": "payments",  "retries": 2, "compensate": "refund"},
    {"name": "confirm",          "service": "orders"}
  ]}
```
Store it in the DB or a config repo. A running job keeps the version it started with, so a change never breaks jobs in flight. Hardcode only for a quick prototype.

---

### Cross Question 9: Four calls come for the same workflow. How do you tell them apart?

**What it means:** Four requests for the same kind of workflow arrive at once. How does the system not mix them up?

**Answer (easy):** Each customer gets their own token number.

**Answer (technical):** Create a unique **`jobId` (UUID)** per request. Use it as the key in the DB, in every queue message, in logs, and as the **correlation ID** in downstream calls. If a client retries the same call, the `Idempotency-Key` makes it the same job. A different key means a different job.

---

### Cross Question 10: Based on the call, what does the workflow do next?

**What it means:** After a step finishes, how is the next step chosen?

**Answer (easy):** Read the card, do the next line.

**Answer (technical):** The worker loads the job and its definition, finds the step after `current_step`, runs it, and saves the result. If the step has a branch (`if payment.method == 'COD' skip charge`), it checks the condition on the stored data. On the last step it marks the job done.

---

### Cross Question 11: Where do the DB, Redis, queue and workers fit? Is there a name for the "save and publish safely" idea?

**What it means:** The first explanation put everything in one service. Show what each part does. Also: how do you avoid saving a job but forgetting to queue it?

**Answer (easy):** DB = the official ledger. Redis = the quick-glance board. Queue = the ticket rail. Workers = the cooks.

**Answer (technical):**
- **Postgres:** source of truth for jobs, outbox and definitions.
- **Redis:** idempotency keys, cached status, rate-limit counters. It can be wiped and nothing is lost.
- **Queue:** buffers work, spreads load, allows retries and replay.
- **Workers:** stateless consumers that scale out.

The pattern name is the **Transactional Outbox**. In one DB transaction, write the job row and an `outbox` row. A separate relay (a poller, or change-data-capture such as Debezium) reads the outbox, publishes to the queue, and marks it sent. This avoids the "dual write" problem. Related terms: **at-least-once delivery** (so consumers must be idempotent) and a **dead-letter queue** (for messages that keep failing).

---

### Cross Question 12: What are the workers? Where do they run?

**What it means:** The word "worker" was not clear. What is it physically, and where is it deployed?

**Answer (easy):** Small programs with one job: take a ticket, do the step, write the result.

**Answer (technical):** Workers are **stateless queue consumers**. They run as:
- **Containers** (ECS or Kubernetes): long or heavy steps, such as video transcoding.
- **Node.js or Java processes** in a consumer group: normal steady steps.
- **Serverless functions** triggered by the queue: short, spiky steps such as checkout.

Scale by adding consumers, up to the number of topic partitions. The Workflow Service is a web service (EC2, App Service or ECS). The worker system is a separate deployment with no public endpoint.

---

### Cross Question 13: Are the workers and serverless functions the actual microservices?

**What it means:** Do workers do the business work themselves, or just call the existing services?

**Answer (easy):** No. They are messengers who go to the real shops.

**Answer (technical):** Workers are **adapters** that call the existing microservices (HTTP or gRPC) for the job. The microservices stay unchanged. Only a step that is itself a serverless function (for example image compression) is the work itself.

---

### Cross Question 14: How do you reconcile state with old microservices that don't know about the queue?

**What it means:** Old services are independent and know nothing about the new system. How do you keep job state correct?

**Answer (easy):** The cook writes "I asked the shop" before, and "the shop said done" after. If a note is missing, a checker goes and asks the shop.

**Answer (technical):**
- The **orchestrator owns the job state**, not the old services.
- Record `STEP_STARTED` before the call and `STEP_DONE` after the response.
- Pass `jobId` as an idempotency key so a retried call is safe.
- Use timeouts and retries with exponential back-off and jitter.
- A scheduled **reconciler** finds steps stuck in `STARTED` too long and asks the service for the true outcome.
- On failure use the **saga pattern**: undo steps in reverse order.
- For services that only answer later: use a callback or a polling step.

---

### Cross Question 15: Since you reply right away, how does the client know the final state?

**What it means:** The system answers immediately and works in the background. How does the client find out when it ends?

**Answer (easy):** The client holds the token and checks the board.

**Answer (technical):** Return `202 Accepted` with `Location: /jobs/{jobId}`. The client calls `GET /jobs/{jobId}` which returns `{status, currentStep, result | error}`. Add a `Retry-After` header to say how often to poll. This is the standard **asynchronous request-reply** pattern.

---

### Cross Question 16: Why use webhooks and notification systems? What is simpler?

**What it means:** A simple status check is enough. Why add heavy push machinery?

**Answer (easy):** Webhooks need extra moving parts. Checking a board is cheap and simple. Start simple.

**Answer (technical):**
- Webhooks need: a subscriber URL registry, signing, retries, dead letters, security.
- WebSocket or SSE need long-lived connections.
- **Polling** needs one GET endpoint and works behind any firewall. The cost is extra requests, which Redis caching makes cheap.

Use webhooks only when server-to-server consumers want push, or when polling load becomes too high. Good line: "Start with polling, add push later as an optional channel."

---

### Cross Question 17: Why do we need a gateway? Could a load balancer or WAF do it?

**What it means:** Justify each box. Is the gateway really needed?

**Answer (easy):** Load balancer = traffic cop. WAF = security guard. Gateway = reception desk that checks your ID and ticket and sends you to the right room.

**Answer (technical):**

| Piece | What it does |
|---|---|
| Load balancer | Spreads traffic across instances. Nothing else. |
| WAF | Blocks attacks (SQL injection, bad bots). |
| **API Gateway** | Authentication, authorization, rate limiting, request validation, routing, versioning, usage plans. |

They are used **together**: WAF, then load balancer or gateway, then services. With a single service and no auth need you could skip the gateway. Here it is justified because there are many workflow types and many clients.

---

### Cross Question 18: What does Redis cache? What is it used for here?

**What it means:** "Caching" is vague. What exactly is stored, and is it the main store?

**Answer (easy):** The quick-glance board, so we don't bother the ledger every second.

**Answer (technical):** Redis is used for:
1. **Job status cache** (`job:{id}`): protects the DB from polling.
2. **Idempotency keys** (`SET NX EX`).
3. **Rate-limit counters** (per API key).

It is **not** the source of truth. If Redis dies, rebuild from the DB. It is not a cache for POST responses. Only the status GET is cached.

---

### Cross Question 19: Write all the CRUD endpoints for a REST resource (for example `user`).

**What it means:** A basic check. A resource is a noun. The HTTP verb says what to do with it.

**Answer (easy):** Noun in the URL (`users`), action in the verb (POST, GET, PUT, PATCH, DELETE).

**Answer (technical):**

| Action | Request | Success |
|---|---|---|
| Create | `POST /users` body `{...}` | `201 Created` + `Location: /users/42` |
| Read list | `GET /users?page=1&limit=20` | `200` |
| Read one | `GET /users/42` | `200` (or `404`) |
| Replace | `PUT /users/42` full body | `200` or `204` |
| Update part | `PATCH /users/42` partial body | `200` |
| Delete | `DELETE /users/42` | `204 No Content` |

Rules: plural nouns, no verbs in the URL (`/users`, not `/getUsers`), correct status codes, ids in the path, filters in the query string.

---

### Cross Question 20: What does the POST method do?

**What it means:** Basic definition, and what is special about it.

**Answer (easy):** "Make a new thing" or "do an action".

**Answer (technical):** POST **creates** a new resource under a collection (the server picks the id) or triggers a process. It is **not idempotent and not safe**: repeating it can create duplicates. That is why we add idempotency keys.

---

### Cross Question 21: What is the difference between POST and PATCH?

**What it means:** Both send data to the server. When do you use which?

**Answer (easy):** POST adds a new person. PATCH fixes one detail about an existing person.

**Answer (technical):** POST targets a **collection** and creates (`/users`). PATCH targets **one item** and changes only the fields sent (`/users/42` with `{"email":"x"}`).

---

### Cross Question 22: What is the difference between PATCH and PUT?

**What it means:** Both update an existing item. What is different?

**Answer (easy):** PUT = replace the whole form with a new one. PATCH = erase and rewrite one line.

**Answer (technical):**
- **PUT** replaces the **entire** resource. Missing fields become empty or default. It is **idempotent**.
- **PATCH** applies a **partial** change. It is **not guaranteed idempotent** (for example `{"op":"increment","field":"count"}` changes every time). A simple "set email to X" patch happens to be idempotent, but the spec does not promise it.

---

### Cross Question 23: Which of these methods are idempotent?

**What it means:** Which methods can be repeated safely without changing the result?

**Answer (easy):** Idempotent = doing it 5 times leaves the same result as doing it once.

**Answer (technical):**

| Method | Safe (no change) | Idempotent |
|---|---|---|
| GET, HEAD, OPTIONS | Yes | Yes |
| PUT | No | **Yes** |
| **DELETE** | No | **Yes** |
| POST | No | **No** |
| PATCH | No | Not guaranteed |

**Common mistake:** saying DELETE is not idempotent. It is. The first call deletes (`204`), the second finds nothing (`404`). The response code differs, but the **server state** is the same (the item is gone). Idempotency is about state, not the response.

---

### Cross Question 24: 10,000 users act at the same time and the DB gets hammered. What do you do?

**What it means:** The scalability question. Too many reads and writes at once.

**Answer (easy):** One cashier and 10,000 customers is chaos. Fix: a waiting line, more cashiers, a notice board for common questions, and tell people to come back later.

**Answer (technical):** Layer the fixes and say why each helps:
1. **No heavy synchronous write per request.** The API saves a small job row and returns. Heavy work goes through the **queue**, which flattens the spike (**load leveling**).
2. **Cache reads** in Redis. Polling hits Redis, not Postgres.
3. **Connection pooling** (PgBouncer), so 10,000 requests don't open 10,000 DB connections.
4. **Read replicas** for reads. The primary only for writes.
5. **Batch writes** (many rows per statement, or flush state updates every few milliseconds).
6. **Indexes** on `jobId`, `status`, `updated_at`. **Partition** big tables by time.
7. **Shard** by `jobId` if one primary still cannot keep up.
8. **Autoscale** the stateless parts (gateway, workflow service, workers).
9. **Rate limit and backpressure** at the gateway (`429 Too Many Requests`), so overload is controlled.

The danger is unbounded synchronous work, not the raw number.

---

### Cross Question 25: What does `Promise.race()` do?

**What it means:** A JavaScript basics question about running promises together.

**Answer (easy):** A race. The first runner to finish wins, even if that runner fell.

**Answer (technical):** Returns a promise that **settles as soon as the first input promise settles** (fulfilled **or** rejected), with that value or reason. Common use: a timeout.
```js
const withTimeout = (p, ms) =>
  Promise.race([p, new Promise((_, rej) => setTimeout(() => rej(new Error('timeout')), ms))]);
```

---

### Cross Question 26: What does `Promise.all()` do?

**What it means:** The partner question to `Promise.race()`.

**Answer (easy):** Wait for everyone. If anyone fails, the whole thing fails.

**Answer (technical):** Takes an array of promises. Resolves with an **array of all results (in input order)** once **all** are fulfilled. **Rejects immediately** with the first rejection (the others keep running, but their results are ignored).
- `Promise.allSettled`: waits for all, never rejects, gives `{status, value | reason}` for each.
- `Promise.any`: first **fulfilled** one, ignores rejections.
```js
const [user, orders] = await Promise.all([getUser(id), getOrders(id)]); // run in parallel
```

---

### Cross Question 27: How is AI changing work culture, and how do you ship features from vague problem statements?

**What it means:** A team and mindset question, not a technical one.

**Answer (easy):** AI makes typing faster, but a human still decides what to build and checks it. When the problem is vague, ask questions and build a small first piece.

**Answer (technical):**
- **AI effect:** faster boilerplate, tests, docs, prototypes and code search. Review, design decisions and ownership stay human. Risks: wrong or insecure code, over-trust, skills fading. Keep code review, tests and CI as the safety net.
- **From vague problem to shipped feature:**
  1. Ask clarifying questions and write down assumptions.
  2. Define the user, the goal and one **success metric**.
  3. Write a **one-page spec** (scope and non-goals).
  4. Ship a **thin vertical slice** behind a feature flag.
  5. Get feedback from use, then iterate.
  6. Measure the metric, then expand or drop.

---

## Quick Revision Card

1. **Reply fast, work later:** `202 + jobId`, queue, workers, poll `GET /jobs/{id}`.
2. **State in the DB**, cache in Redis, never in worker memory.
3. **POST is not idempotent:** use an `Idempotency-Key`.
4. **Outbox** so a job is never saved but not queued.
5. **Saga** (undo in reverse order) when a step fails across services.
6. **Gateway** = auth, rate limit, routing. Load balancer and WAF do different jobs.
7. **Idempotent:** GET, PUT, DELETE (yes), POST (no), PATCH (maybe).
8. **10,000 users:** queue + cache + replicas + pooling + rate limit.
9. **`Promise.race`** = first to settle. **`Promise.all`** = all succeed or fail.
10. Name the tools: Temporal, AWS Step Functions, Kafka, SQS, Redis, PgBouncer.


---

## Table Structure (Laravel migrations)

Four tables are ours. Laravel already has its own `jobs` and `failed_jobs` tables for the queue, so **do not name our table `jobs`**. We use `workflow_jobs`.

```
workflow_steps  (the recipe)          workflow_jobs  (one row per request)
  workflow_type + position              id (uuid)  <-- this is the jobId
  name, service, required               status, input, result, error, user_id
  max_attempts, compensate_action       idempotency_key (unique), cancel_requested
        |                                  |             |
        | copied when a job starts         | has many    | has many
        v                                  v             v
workflow_job_steps (one row per step of a job)         outbox (to queue)
  workflow_job_id, position, name, required              workflow_job_id
  status, attempts, retry_rounds, next_retry_at          step_name, sent_at
  output, last_error
```

### 1. `workflow_steps`: the recipe (written once, changed rarely)

```php
Schema::create('workflow_steps', function (Blueprint $t) {
    $t->id();
    $t->string('workflow_type');                       // 'checkout', 'media'
    $t->unsignedSmallInteger('position');              // 1, 2, 3...
    $t->string('name');                                // 'charge'
    $t->string('service');                             // which service to call
    $t->boolean('required')->default(true);            // mandatory or optional
    $t->unsignedTinyInteger('max_attempts')->default(3);
    $t->string('compensate_action')->nullable();       // undo action, e.g. 'refund'
    $t->unique(['workflow_type', 'position']);
});
```

### 2. `workflow_jobs`: one row per request (the job card)

```php
Schema::create('workflow_jobs', function (Blueprint $t) {
    $t->uuid('id')->primary();                         // the jobId the client gets
    $t->string('type');                                // 'checkout'
    $t->string('status')->default('PENDING')->index(); // see Status words
    $t->string('idempotency_key')->unique();           // stops duplicates
    $t->json('input');                                 // what the client sent
    $t->foreignId('user_id')->index();                 // owner: only they can read the job
    $t->string('request_hash', 64);                    // detects same key + different body
    $t->boolean('cancel_requested')->default(false);   // user pressed cancel
    $t->json('result')->nullable();
    $t->text('error')->nullable();
    $t->timestamp('finished_at')->nullable();
    $t->timestamps();
    $t->index(['status', 'created_at']);               // admin lists by status
});
```

### 3. `workflow_job_steps`: one row per step of each job

```php
Schema::create('workflow_job_steps', function (Blueprint $t) {
    $t->id();
    $t->foreignUuid('workflow_job_id')->constrained('workflow_jobs')->cascadeOnDelete();
    $t->unsignedSmallInteger('position');
    $t->string('name');
    $t->string('service');
    $t->boolean('required')->default(true);
    $t->string('compensate_action')->nullable();
    $t->string('status')->default('PENDING');          // PENDING, RUNNING, SUCCEEDED, FAILED, COMPENSATED
    $t->unsignedTinyInteger('attempts')->default(0);   // tries inside one run
    $t->unsignedTinyInteger('retry_rounds')->default(0); // later retry rounds (optional steps)
    $t->timestamp('next_retry_at')->nullable();
    $t->json('output')->nullable();                    // data the next steps may need
    $t->text('last_error')->nullable();
    $t->timestamp('started_at')->nullable();
    $t->timestamp('finished_at')->nullable();
    $t->timestamps();
    $t->unique(['workflow_job_id', 'name']);
    $t->index(['status', 'required', 'next_retry_at']); // retry command uses this
});
```

### 4. `outbox`: "please queue this" messages

```php
Schema::create('outbox', function (Blueprint $t) {
    $t->id();
    $t->foreignUuid('workflow_job_id')->constrained('workflow_jobs')->cascadeOnDelete();
    $t->string('step_name');
    $t->timestamp('sent_at')->nullable()->index();     // null = not queued yet
    $t->timestamps();
});
```

### Column guide: every column, what it holds, and when it is used

Read these tables like a dictionary. "Written by" and "Read by" tell you which part of the system touches the column.

#### Table 1: `workflow_steps` (the recipe)

One row per step, per workflow type. You insert these once (a seeder), and rarely change them.

| Column | Type | What it holds | Use case | Written by | Read by |
|---|---|---|---|---|---|
| `id` | bigint | Row id | Primary key | DB | - |
| `workflow_type` | string | `checkout`, `media` | Groups the steps of one workflow. Chosen from the route or the request `type` | Seeder / admin | `WorkflowStarter` |
| `position` | smallint | 1, 2, 3... | Order of steps. The next step is the next higher `position` | Seeder | `WorkflowStarter` |
| `name` | string | `reserveInventory`, `charge` | Name of the step. Also used in queue messages and logs | Seeder | `WorkflowStarter` |
| `service` | string | `inventory`, `payments` | Tells `StepRunner` which service to call | Seeder | `StepRunner` (through the copy) |
| `required` | boolean | true or false | **Mandatory vs optional.** Mandatory failure triggers undo. Optional failure triggers retry later | Seeder | `WorkflowStarter` (copied) |
| `max_attempts` | tinyint | 3 | How many tries a step may get. Can feed `$tries` in `RunStep` | Seeder | `WorkflowStarter` (copied) |
| `compensate_action` | string, null | `refund`, `releaseInventory` | The **undo** action. `NULL` means the step cannot be undone | Seeder | `WorkflowUndo` (through the copy) |

Unique index on (`workflow_type`, `position`): two steps can't share a position.

#### Table 2: `workflow_jobs` (one row per request)

This is the **job card**. Its `id` is the `jobId` the client holds.

| Column | Type | What it holds | Use case | Written by | Read by |
|---|---|---|---|---|---|
| `id` | uuid | The `jobId` | What the client uses in `GET /jobs/{id}`. Also the correlation id in logs and in calls to other services | `WorkflowStarter` | Everything |
| `type` | string | `checkout` | Which workflow this job runs | `WorkflowStarter` | Admin page, logs |
| `status` | string | `PENDING`, `RUNNING`, `SUCCEEDED`, `SUCCEEDED_WITH_WARNINGS`, `COMPENSATING`, `COMPENSATED`, `NEEDS_ATTENTION` | The overall state. Shown to the user. Admin filters by it | `RunStep`, `WorkflowUndo`, `finish()` | `JobController`, admin page, watchdog |
| `idempotency_key` | string, unique | The `Idempotency-Key` header | **Stops duplicates.** The unique index rejects a second job with the same key | `WorkflowStarter` | `WorkflowStarter` |
| `request_hash` | string(64) | SHA-256 of the input | Detects the same key being reused with a different body (return `422`) | `WorkflowStarter` | `WorkflowStarter` |
| `user_id` | bigint | The owner | Only the owner can read or cancel the job (others get `404`) | `WorkflowStarter` | `JobController`, cancel |
| `input` | json | What the client sent | Steps read it (cart id, amount) | `WorkflowStarter` | `StepRunner` |
| `result` | json, null | Final data to return | What the client gets when the job is done | `finish()` | `JobController` |
| `error` | text, null | Job-level error | Shown when the job fails or needs attention | `WorkflowUndo` | `JobController`, admin page |
| `cancel_requested` | boolean | true after the user cancels | Checked before every step. If true, stop and undo | Cancel endpoint | `RunStep` |
| `finished_at` | timestamp, null | When the job ended | Cleanup of old jobs, duration metrics | `finish()`, `WorkflowUndo` | Cleanup command |
| `created_at`, `updated_at` | timestamps | - | The watchdog finds jobs stuck in `PENDING`. Sorting in the admin page | Laravel | Watchdog, admin page |

Indexes: `status`, and (`status`, `created_at`), so the admin page and watchdog stay fast.

#### Table 3: `workflow_job_steps` (one row per step of each job)

Copied from `workflow_steps` when the job starts, then updated as the step runs. Copying freezes the recipe for that job, so a later recipe change cannot break a running job.

| Column | Type | What it holds | Use case | Written by | Read by |
|---|---|---|---|---|---|
| `id` | bigint | Row id | Primary key | DB | - |
| `workflow_job_id` | uuid (FK) | The parent job | Links the step to its job. Deleting the job deletes its steps | `WorkflowStarter` | Everything |
| `position` | smallint | Order | Picks the next step. Undo runs in **reverse** `position` | `WorkflowStarter` | `RunStep`, `WorkflowUndo` |
| `name` | string | Step name | With `workflow_job_id` it identifies the step in a queue message | `WorkflowStarter` | `RunStep` |
| `service` | string | Which service to call | `StepRunner` picks the right service | `WorkflowStarter` | `StepRunner` |
| `required` | boolean | Mandatory or optional | Decides the failure path (undo vs retry later) | `WorkflowStarter` | `RunStep::failed()` |
| `compensate_action` | string, null | Undo action | `WorkflowUndo` calls it for each succeeded step | `WorkflowStarter` | `WorkflowUndo` |
| `status` | string | `PENDING`, `RUNNING`, `SUCCEEDED`, `FAILED`, `COMPENSATED` | The state of this step. `SUCCEEDED` makes a duplicate queue message harmless | `RunStep`, `WorkflowUndo` | `RunStep`, watchdog, admin page |
| `attempts` | tinyint | Tries in the current run | The watchdog stops re-dispatching after a limit | `RunStep` | Watchdog |
| `retry_rounds` | tinyint | Later retry rounds (optional steps) | After 5 rounds, stop and alert the admin | `RunStep::failed()` | Retry command |
| `next_retry_at` | timestamp, null | When to try again | The retry command picks failed optional steps whose time has come. `NULL` = no more retries | `RunStep::failed()` | Retry command |
| `output` | json, null | What the step returned | Later steps may need it (the `reservationId` for the charge). Undo may need it too | `RunStep` | `StepRunner`, `WorkflowUndo` |
| `last_error` | text, null | The last error message | Shown to the admin so they know why it failed | `RunStep::failed()` | Admin page, `JobController` |
| `started_at` | timestamp, null | When the step began | The watchdog finds steps `RUNNING` too long | `RunStep` | Watchdog |
| `finished_at` | timestamp, null | When it ended | Timing metrics | `RunStep` | Metrics |
| `created_at`, `updated_at` | timestamps | - | - | Laravel | - |

Unique index on (`workflow_job_id`, `name`): a job never has two rows for the same step. Index on (`status`, `required`, `next_retry_at`): the retry command uses it.

#### Table 4: `outbox` (messages waiting for the queue)

| Column | Type | What it holds | Use case | Written by | Read by |
|---|---|---|---|---|---|
| `id` | bigint | Row id | Primary key | DB | - |
| `workflow_job_id` | uuid (FK) | The job | Which job to run | `WorkflowStarter` (in the transaction) | `SendOutbox` command |
| `step_name` | string | The step to queue | Which step to run first | `WorkflowStarter` | `SendOutbox` command |
| `sent_at` | timestamp, null | When it was queued | `NULL` = not queued yet. The command sends rows where this is `NULL`, then sets it | `SendOutbox` command | `SendOutbox` command, watchdog |
| `created_at`, `updated_at` | timestamps | - | - | Laravel | - |

#### Tables Laravel gives you (do not create these yourself)

| Table | Created by | Use case |
|---|---|---|
| `jobs` | `php artisan queue:table`, only if you use the **database** queue driver | Laravel's own queue storage. Not our job card |
| `failed_jobs` | `php artisan queue:failed-table` | A queue job that used up all its tries lands here. `php artisan queue:retry` reads it. Horizon shows it |

#### How the four tables work together (one request)

1. `POST /checkout`: `WorkflowStarter` reads **`workflow_steps`**, then in one transaction writes **`workflow_jobs`** (1 row), **`workflow_job_steps`** (5 rows) and **`outbox`** (1 row).
2. `SendOutbox` reads **`outbox`** (`sent_at IS NULL`), queues the step, sets `sent_at`.
3. `RunStep` reads and updates **`workflow_job_steps`** (`status`, `attempts`, `output`), and updates **`workflow_jobs.status`**.
4. On failure, `RunStep::failed()` writes `last_error`, `retry_rounds` and `next_retry_at`, or `WorkflowUndo` reads the succeeded steps in reverse.
5. `GET /jobs/{id}` reads **`workflow_jobs`** and **`workflow_job_steps`**.
6. The retry command, the watchdog and the cleanup command read these same tables on a schedule.

### Sample rows: a checkout where `sendEmail` failed

`workflow_jobs`

| id | type | status | idempotency_key |
|---|---|---|---|
| 9f1c... | checkout | SUCCEEDED_WITH_WARNINGS | abc123 |

`workflow_job_steps`

| position | name | required | status | retry_rounds | next_retry_at | last_error |
|---|---|---|---|---|---|---|
| 1 | reserveInventory | yes | SUCCEEDED | 0 | - | - |
| 2 | reservePayment | yes | SUCCEEDED | 0 | - | - |
| 3 | charge | yes | SUCCEEDED | 0 | - | - |
| 4 | sendEmail | no | FAILED | 1 | in 10 min | SMTP timeout |
| 5 | updateAnalytics | no | SUCCEEDED | 0 | - | - |

The admin page shows this job because its status is `SUCCEEDED_WITH_WARNINGS`. The retry command will try `sendEmail` again in 10 minutes.

### Models (relations only)

```php
class WorkflowJob extends Model
{
    use HasUuids;
    protected $guarded = [];
    protected $casts = ['input' => 'array', 'result' => 'array', 'status' => JobStatus::class];

    public function steps() { return $this->hasMany(WorkflowJobStep::class)->orderBy('position'); }
}

class WorkflowJobStep extends Model
{
    protected $guarded = [];
    protected $casts = ['output' => 'array', 'required' => 'boolean', 'status' => StepStatus::class];

    public function job() { return $this->belongsTo(WorkflowJob::class, 'workflow_job_id'); }
}
```
