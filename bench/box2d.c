// Runs the scene files of scenes.py with Box2D, in the same way as flat.blood.
// box2d FILE STEPS time [THREADS] | box2d FILE STEPS dump EVERY [THREADS]
#include "box2d/box2d.h"

#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#ifdef _WIN32
#include <windows.h>
static double now( void )
{
	LARGE_INTEGER f, c;
	QueryPerformanceFrequency( &f );
	QueryPerformanceCounter( &c );
	return c.QuadPart * 1e6 / f.QuadPart;
}
#else
#include <time.h>
static double now( void )
{
	struct timespec t;
	clock_gettime( CLOCK_MONOTONIC, &t );
	return t.tv_sec * 1e6 + t.tv_nsec * 1e-3;
}
#endif

static float* words;
static size_t at, count;
static float next( void ) { return words[at++]; }
static b2Vec2 v2( void )
{
	b2Vec2 v;
	v.x = next();
	v.y = next();
	return v;
}
static b2Rot rot( void )
{
	b2Rot q;
	q.c = next();
	q.s = next();
	return b2NormalizeRot( q );
}
static int by_size( const void* a, const void* b )
{
	double x = *(const double*)a, y = *(const double*)b;
	return x < y ? -1 : x > y;
}

int main( int argc, char** argv )
{
	FILE* f = fopen( argv[1], "rb" );
	fseek( f, 0, SEEK_END );
	count = ftell( f ) / 4;
	rewind( f );
	words = malloc( count * 4 );
	fread( words, 4, count, f );
	fclose( f );
	int steps = atoi( argv[2] );
	int every = strcmp( argv[3], "dump" ) == 0 ? atoi( argv[4] ) : 0;

	b2WorldDef wd = b2DefaultWorldDef();
	wd.gravity = v2();
	int substeps = (int)next();
	wd.enableSleep = next() > 0.0f;
	// With more than one worker and no callbacks it uses its own threads.
	int last = every ? 5 : 4;
	wd.workerCount = argc > last ? atoi( argv[last] ) : 1;
	b2WorldId w = b2CreateWorld( &wd );
	b2BodyId* bodies = malloc( count * sizeof( b2BodyId ) );
	b2Vec2* rays = malloc( ( count + 1 ) * sizeof( b2Vec2 ) );
	int n = 0, ray_count = 0;
	while ( at < count )
	{
		int op = (int)next();
		if ( op == 0 )
		{
			b2BodyDef d = b2DefaultBodyDef();
			d.type = (b2BodyType)(int)next();
			d.position = v2();
			d.rotation = rot();
			d.linearVelocity = v2();
			d.angularVelocity = next();
			d.isBullet = next() > 0.0f;
			bodies[n++] = b2CreateBody( w, &d );
		}
		else if ( op <= 5 )
		{
			b2ShapeDef d = b2DefaultShapeDef();
			d.material.friction = next();
			d.material.restitution = next();
			d.density = next();
			d.filter.categoryBits = (uint64_t)next();
			d.filter.maskBits = (uint64_t)next();
			b2BodyId b = bodies[n - 1];
			if ( op == 1 )
			{
				b2Circle s;
				s.center = v2();
				s.radius = next();
				b2CreateCircleShape( b, &d, &s );
			}
			else if ( op == 2 )
			{
				b2Capsule s;
				s.center1 = v2();
				s.center2 = v2();
				s.radius = next();
				b2CreateCapsuleShape( b, &d, &s );
			}
			else if ( op == 3 )
			{
				b2Vec2 h = v2();
				b2Vec2 p = v2();
				b2Rot q = rot();
				b2Polygon s = b2MakeOffsetRoundedBox( h.x, h.y, p, q, next() );
				b2CreatePolygonShape( b, &d, &s );
			}
			else if ( op == 4 )
			{
				float r = next();
				int k = (int)next();
				b2Vec2 p[8];
				for ( int i = 0; i < k; ++i ) p[i] = v2();
				b2Hull hull = b2ComputeHull( p, k );
				if ( hull.count > 0 )
				{
					b2Polygon s = b2MakePolygon( &hull, r );
					b2CreatePolygonShape( b, &d, &s );
				}
			}
			else
			{
				b2Segment s;
				s.point1 = v2();
				s.point2 = v2();
				b2CreateSegmentShape( b, &d, &s );
			}
		}
		else if ( op == 6 )
		{
			int kind = (int)next();
			b2BodyId a = bodies[(int)next()], b = bodies[(int)next()];
			b2Transform fa, fb;
			fa.p = v2();
			fa.q = b2MakeRot( next() );
			fb.p = v2();
			fb.q = b2MakeRot( next() );
			bool collide = next() > 0.0f;
			float length = next();
			bool limit = next() > 0.0f;
			float low = next(), high = next();
			bool motor = next() > 0.0f;
			float speed = next(), most = next();
			bool spring = next() > 0.0f;
			float hertz = next(), damping = next(), target = next();
#define COMMON                                                                                                                             \
	d.base.bodyIdA = a, d.base.bodyIdB = b, d.base.localFrameA = fa, d.base.localFrameB = fb, d.base.collideConnected = collide;        \
	d.enableLimit = limit, d.enableMotor = motor, d.motorSpeed = speed, d.enableSpring = spring, d.hertz = hertz, d.dampingRatio = damping
			if ( kind == 0 )
			{
				b2RevoluteJointDef d = b2DefaultRevoluteJointDef();
				COMMON;
				d.lowerAngle = low, d.upperAngle = high, d.maxMotorTorque = most, d.targetAngle = target;
				b2CreateRevoluteJoint( w, &d );
			}
			else if ( kind == 1 )
			{
				b2DistanceJointDef d = b2DefaultDistanceJointDef();
				COMMON;
				d.minLength = low, d.maxLength = high, d.maxMotorForce = most, d.length = length;
				// Limits and motors work only with the spring on; without one its strength is 0.
				if ( limit || motor ) d.enableSpring = true;
				if ( !spring ) d.hertz = 0.0f;
				b2CreateDistanceJoint( w, &d );
			}
			else if ( kind == 2 )
			{
				b2PrismaticJointDef d = b2DefaultPrismaticJointDef();
				COMMON;
				d.lowerTranslation = low, d.upperTranslation = high, d.maxMotorForce = most, d.targetTranslation = target;
				b2CreatePrismaticJoint( w, &d );
			}
			else if ( kind == 5 )
			{
				b2WheelJointDef d = b2DefaultWheelJointDef();
				COMMON;
				d.lowerTranslation = low, d.upperTranslation = high, d.maxMotorTorque = most;
				b2CreateWheelJoint( w, &d );
			}
			else
			{
				b2WeldJointDef d = b2DefaultWeldJointDef();
				d.base.bodyIdA = a, d.base.bodyIdB = b, d.base.localFrameA = fa, d.base.localFrameB = fb;
				d.base.collideConnected = collide;
				if ( spring ) d.linearHertz = d.angularHertz = hertz, d.linearDampingRatio = d.angularDampingRatio = damping;
				b2CreateWeldJoint( w, &d );
			}
		}
		else
		{
			rays[2 * ray_count] = v2();
			rays[2 * ray_count + 1] = v2();
			ray_count += 1;
		}
	}

	if ( every > 0 )
	{
		for ( int k = 0; k <= steps; ++k )
		{
			if ( k % every == 0 )
			{
				b2Counters c = b2World_GetCounters( w );
				printf( "s %d %d %d %d\n", k, b2World_GetAwakeBodyCount( w ), c.contactCount, 0 );
				for ( int i = 0; i < n; ++i )
				{
					b2Transform t = b2Body_GetTransform( bodies[i] );
					b2Vec2 v = b2Body_GetLinearVelocity( bodies[i] );
					printf( "%.9g %.9g %.9g %.9g %.9g %.9g %.9g\n", t.p.x, t.p.y, t.q.c, t.q.s, v.x, v.y, b2Body_GetAngularVelocity( bodies[i] ) );
				}
			}
			if ( k < steps ) b2World_Step( w, 1.0f / 60.0f, substeps );
		}
		for ( int i = 0; i < ray_count; ++i )
		{
			b2RayResult r = b2World_CastRayClosest( w, rays[2 * i], b2Sub( rays[2 * i + 1], rays[2 * i] ), b2DefaultQueryFilter() );
			if ( r.hit ) printf( "r %.9g %.9g %.9g\n", r.fraction, r.normal.x, r.normal.y );
			else printf( "r -1 0 0\n" );
		}
		return 0;
	}

	double* us = malloc( steps * sizeof( double ) );
	double sum = 0.0;
	for ( int k = 0; k < steps; ++k )
	{
		double t0 = now();
		b2World_Step( w, 1.0f / 60.0f, substeps );
		us[k] = now() - t0;
		sum += us[k];
	}
	qsort( us, steps, sizeof( double ), by_size );
	b2Counters c = b2World_GetCounters( w );
	int touching = 0, overflow = 0;
	for ( int i = 0; i < 24; ++i ) touching += c.colorCounts[i];
	// The colours hold joints as well.
	touching = touching > c.jointCount ? touching - c.jointCount : 0;
	printf( "mean %g p50 %g p99 %g max %g bodies %d awake %d contacts %d touching %d joints %d recycled %d overflow %d bytes %lld allocs 0", sum / steps,
			us[steps / 2], us[steps * 99 / 100], us[steps - 1], c.bodyCount, b2World_GetAwakeBodyCount( w ), c.contactCount, touching,
			c.jointCount, c.recycledContactCount, overflow, (long long)c.byteCount );
	if ( ray_count > 0 )
	{
		int hits = 0;
		double t0 = now();
		for ( int k = 0; k < 10; ++k )
			for ( int i = 0; i < ray_count; ++i )
				hits += b2World_CastRayClosest( w, rays[2 * i], b2Sub( rays[2 * i + 1], rays[2 * i] ), b2DefaultQueryFilter() ).hit;
		printf( " ray_ns %g hits %d", ( now() - t0 ) * 1000.0 / ( 10.0 * ray_count ), hits / 10 );
	}
	printf( "\n" );
	return 0;
}
