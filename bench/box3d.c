// Runs the scene files of scenes.py with Box3D, in the same way as solid.blood.
// box3d FILE STEPS time [THREADS] | box3d FILE STEPS dump EVERY [THREADS]
#include "box3d/box3d.h"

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
static b3Vec3 v3( void )
{
	b3Vec3 v;
	v.x = next();
	v.y = next();
	v.z = next();
	return v;
}
static b3Quat quat( void )
{
	b3Quat q;
	q.v = v3();
	q.s = next();
	return b3NormalizeQuat( q );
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

	b3WorldDef wd = b3DefaultWorldDef();
	wd.gravity = v3();
	int substeps = (int)next();
	wd.enableSleep = next() > 0.0f;
	// With more than one worker and no callbacks it uses its own threads.
	int last = every ? 5 : 4;
	wd.workerCount = argc > last ? atoi( argv[last] ) : 1;
	b3WorldId w = b3CreateWorld( &wd );
	b3BodyId* bodies = malloc( count * sizeof( b3BodyId ) );
	b3Vec3* rays = malloc( ( count + 1 ) * sizeof( b3Vec3 ) );
	int n = 0, ray_count = 0;
	while ( at < count )
	{
		int op = (int)next();
		if ( op == 0 )
		{
			b3BodyDef d = b3DefaultBodyDef();
			d.type = (b3BodyType)(int)next();
			d.position = v3();
			d.rotation = quat();
			d.linearVelocity = v3();
			d.angularVelocity = v3();
			d.isBullet = next() > 0.0f;
			bodies[n++] = b3CreateBody( w, &d );
		}
		else if ( op <= 4 || op == 8 || op == 9 )
		{
			b3ShapeDef d = b3DefaultShapeDef();
			d.baseMaterial.friction = next();
			d.baseMaterial.restitution = next();
			d.density = next();
			d.filter.categoryBits = (uint64_t)next();
			d.filter.maskBits = (uint64_t)next();
			b3BodyId b = bodies[n - 1];
			if ( op == 1 )
			{
				b3Sphere s;
				s.center = v3();
				s.radius = next();
				b3CreateSphereShape( b, &d, &s );
			}
			else if ( op == 2 )
			{
				b3Capsule s;
				s.center1 = v3();
				s.center2 = v3();
				s.radius = next();
				b3CreateCapsuleShape( b, &d, &s );
			}
			else if ( op == 3 )
			{
				b3Vec3 h = v3();
				b3Transform t;
				t.p = v3();
				t.q = quat();
				b3BoxHull s = b3MakeTransformedBoxHull( h.x, h.y, h.z, t );
				b3CreateHullShape( b, &d, &s.base );
			}
			else if ( op == 8 )
			{
				b3MeshDef m = { 0 };
				m.vertexCount = (int)next();
				m.triangleCount = (int)next();
				m.identifyEdges = true;
				m.vertices = malloc( m.vertexCount * sizeof( b3Vec3 ) );
				m.indices = malloc( m.triangleCount * 3 * sizeof( int32_t ) );
				for ( int i = 0; i < m.vertexCount; ++i ) m.vertices[i] = v3();
				for ( int i = 0; i < 3 * m.triangleCount; ++i ) m.indices[i] = (int)next();
				b3CreateMeshShape( b, &d, b3CreateMesh( &m, NULL, 0 ), (b3Vec3){ 1.0f, 1.0f, 1.0f } );
			}
			else if ( op == 9 )
			{
				b3HeightFieldDef h = { 0 };
				h.countX = (int)next();
				h.countZ = (int)next();
				h.scale.x = next();
				h.scale.y = 1.0f;
				h.scale.z = next();
				int k = h.countX * h.countZ;
				h.heights = malloc( k * sizeof( float ) );
				h.materialIndices = calloc( k, 1 );
				h.globalMinimumHeight = 1e6f, h.globalMaximumHeight = -1e6f;
				for ( int i = 0; i < k; ++i )
				{
					h.heights[i] = next();
					h.globalMinimumHeight = b3MinFloat( h.globalMinimumHeight, h.heights[i] );
					h.globalMaximumHeight = b3MaxFloat( h.globalMaximumHeight, h.heights[i] );
				}
				b3CreateHeightFieldShape( b, &d, b3CreateHeightField( &h ) );
			}
			else
			{
				int k = (int)next();
				b3Vec3 p[64];
				for ( int i = 0; i < k; ++i ) p[i] = v3();
				b3HullData* hull = b3CreateHull( p, k, k );
				b3CreateHullShape( b, &d, hull );
				b3DestroyHull( hull );
			}
		}
		else if ( op == 6 )
		{
			int kind = (int)next();
			b3BodyId a = bodies[(int)next()], b = bodies[(int)next()];
			b3Transform fa, fb;
			fa.p = v3();
			fa.q = quat();
			fb.p = v3();
			fb.q = quat();
			bool collide = next() > 0.0f;
			float length = next();
			bool limit = next() > 0.0f;
			float low = next(), high = next();
			bool motor = next() > 0.0f;
			float speed = next(), most = next();
			bool spring = next() > 0.0f;
			float hertz = next(), damping = next(), target = next();
			bool has_cone = next() > 0.0f;
			float cone = next();
#define COMMON                                                                                                                             \
	d.base.bodyIdA = a, d.base.bodyIdB = b, d.base.localFrameA = fa, d.base.localFrameB = fb, d.base.collideConnected = collide;        \
	d.enableLimit = limit, d.enableMotor = motor, d.motorSpeed = speed, d.enableSpring = spring, d.hertz = hertz, d.dampingRatio = damping
			if ( kind == 0 )
			{
				b3RevoluteJointDef d = b3DefaultRevoluteJointDef();
				COMMON;
				d.lowerAngle = low, d.upperAngle = high, d.maxMotorTorque = most, d.targetAngle = target;
				b3CreateRevoluteJoint( w, &d );
			}
			else if ( kind == 1 )
			{
				b3DistanceJointDef d = b3DefaultDistanceJointDef();
				COMMON;
				d.minLength = low, d.maxLength = high, d.maxMotorForce = most, d.length = length;
				// Limits and motors work only with the spring on; without one its strength is 0.
				if ( limit || motor ) d.enableSpring = true;
				if ( !spring ) d.hertz = 0.0f;
				b3CreateDistanceJoint( w, &d );
			}
			else if ( kind == 2 )
			{
				b3PrismaticJointDef d = b3DefaultPrismaticJointDef();
				COMMON;
				d.lowerTranslation = low, d.upperTranslation = high, d.maxMotorForce = most, d.targetTranslation = target;
				b3CreatePrismaticJoint( w, &d );
			}
			else if ( kind == 4 )
			{
				b3SphericalJointDef d = b3DefaultSphericalJointDef();
				d.base.bodyIdA = a, d.base.bodyIdB = b, d.base.localFrameA = fa, d.base.localFrameB = fb;
				d.base.collideConnected = collide;
				d.enableSpring = spring, d.hertz = hertz, d.dampingRatio = damping;
				d.enableConeLimit = has_cone, d.coneAngle = cone;
				d.enableTwistLimit = limit, d.lowerTwistAngle = low, d.upperTwistAngle = high;
				b3CreateSphericalJoint( w, &d );
			}
			else if ( kind == 5 )
			{
				b3WheelJointDef d = b3DefaultWheelJointDef();
				d.base.bodyIdA = a, d.base.bodyIdB = b, d.base.localFrameA = fa, d.base.localFrameB = fb;
				d.base.collideConnected = collide;
				d.enableSuspensionSpring = spring, d.suspensionHertz = hertz, d.suspensionDampingRatio = damping;
				d.enableSuspensionLimit = limit, d.lowerSuspensionLimit = low, d.upperSuspensionLimit = high;
				d.enableSpinMotor = motor, d.spinSpeed = speed, d.maxSpinTorque = most;
				d.enableSteering = next() > 0.0f;
				if ( d.enableSteering )
				{
					d.targetSteeringAngle = next(), d.steeringHertz = next(), d.steeringDampingRatio = next();
					d.maxSteeringTorque = next();
				}
				b3CreateWheelJoint( w, &d );
			}
			else
			{
				b3WeldJointDef d = b3DefaultWeldJointDef();
				d.base.bodyIdA = a, d.base.bodyIdB = b, d.base.localFrameA = fa, d.base.localFrameB = fb;
				d.base.collideConnected = collide;
				if ( spring ) d.linearHertz = d.angularHertz = hertz, d.linearDampingRatio = d.angularDampingRatio = damping;
				b3CreateWeldJoint( w, &d );
			}
		}
		else
		{
			rays[2 * ray_count] = v3();
			rays[2 * ray_count + 1] = v3();
			ray_count += 1;
		}
	}

	if ( every > 0 )
	{
		for ( int k = 0; k <= steps; ++k )
		{
			if ( k % every == 0 )
			{
				b3Counters c = b3World_GetCounters( w );
				printf( "s %d %d %d %d\n", k, b3World_GetAwakeBodyCount( w ), c.contactCount, 0 );
				for ( int i = 0; i < n; ++i )
				{
					b3WorldTransform t = b3Body_GetTransform( bodies[i] );
					b3Vec3 v = b3Body_GetLinearVelocity( bodies[i] );
					b3Vec3 r = b3Body_GetAngularVelocity( bodies[i] );
					printf( "%.9g %.9g %.9g %.9g %.9g %.9g %.9g %.9g %.9g %.9g %.9g %.9g %.9g\n", (double)t.p.x, (double)t.p.y, (double)t.p.z, t.q.v.x,
							t.q.v.y, t.q.v.z, t.q.s, v.x, v.y, v.z, r.x, r.y, r.z );
				}
			}
			if ( k < steps ) b3World_Step( w, 1.0f / 60.0f, substeps );
		}
		for ( int i = 0; i < ray_count; ++i )
		{
			b3RayResult r = b3World_CastRayClosest( w, rays[2 * i], b3Sub( rays[2 * i + 1], rays[2 * i] ), b3DefaultQueryFilter() );
			if ( r.hit ) printf( "r %.9g %.9g %.9g %.9g\n", r.fraction, r.normal.x, r.normal.y, r.normal.z );
			else printf( "r -1 0 0 0\n" );
		}
		return 0;
	}

	double* us = malloc( steps * sizeof( double ) );
	double sum = 0.0;
	for ( int k = 0; k < steps; ++k )
	{
		double t0 = now();
		b3World_Step( w, 1.0f / 60.0f, substeps );
		us[k] = now() - t0;
		sum += us[k];
	}
	qsort( us, steps, sizeof( double ), by_size );
	b3Counters c = b3World_GetCounters( w );
	int touching = 0, overflow = 0;
	for ( int i = 0; i < 24; ++i ) touching += c.colorCounts[i];
	// The colours hold joints as well.
	touching = touching > c.jointCount ? touching - c.jointCount : 0;
	printf( "mean %g p50 %g p99 %g max %g bodies %d awake %d contacts %d touching %d joints %d recycled %d overflow %d bytes %lld allocs 0", sum / steps,
			us[steps / 2], us[steps * 99 / 100], us[steps - 1], c.bodyCount, b3World_GetAwakeBodyCount( w ), c.contactCount, touching,
			c.jointCount, c.recycledContactCount, overflow, (long long)c.byteCount );
	if ( ray_count > 0 )
	{
		int hits = 0;
		double t0 = now();
		for ( int k = 0; k < 10; ++k )
			for ( int i = 0; i < ray_count; ++i )
				hits += b3World_CastRayClosest( w, rays[2 * i], b3Sub( rays[2 * i + 1], rays[2 * i] ), b3DefaultQueryFilter() ).hit;
		printf( " ray_ns %g hits %d", ( now() - t0 ) * 1000.0 / ( 10.0 * ray_count ), hits / 10 );
	}
	printf( "\n" );
	return 0;
}
