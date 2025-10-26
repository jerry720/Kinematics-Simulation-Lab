from flask import Flask
from flask_restful import Api, Resource, reqparse, abort, fields, marshal_with
from flask_sqlalchemy import SQLAlchemy


# set up flask app
app = Flask(__name__)
api = Api(app)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///modules/main_database.db' #configure the location of the database(relative path)
db = SQLAlchemy(app)


# define the accounts class
class AccountModel(db.Model):
    __tablename__ = 'Accounts'
    email = db.Column(db.String(255), primary_key=True)
    username = db.Column(db.String(255), nullable=False)
    password = db.Column(db.String(255), nullable=False)
    salt = db.Column(db.Text, nullable=False)


class SimulationModel(db.Model):
    __tablename__ = 'Simulations'
    simulation_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    date_created = db.Column(db.String(255), nullable=False)
    simulation_name = db.Column(db.String(255), nullable=False)
    simulation_description = db.Column(db.String(255), nullable=True)
    drag_coefficient = db.Column(db.Float, nullable=False)
    gravity_x = db.Column(db.Float, nullable=False)
    gravity_y = db.Column(db.Float, nullable=False)
    email = db.Column(db.String(255), db.ForeignKey('Accounts.email'), nullable=False)


class ObjectModel(db.Model):
    __tablename__ = 'Objects'
    object_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    radius = db.Column(db.Integer, nullable=False)
    position_x = db.Column(db.Float, nullable=False)
    position_y = db.Column(db.Float, nullable=False)
    velocity_x = db.Column(db.Float, nullable=False)
    velocity_y = db.Column(db.Float, nullable=False)
    acceleration = db.Column(db.Float, nullable=False)
    restitution = db.Column(db.Float, nullable=False)
    simulation_id = db.Column(db.Integer, db.ForeignKey('Simulations.simulation_id'), nullable=False)

db.create_all()

# request parsers
account_put_args = reqparse.RequestParser() # for creating new account
account_put_args.add_argument('email', type=str, help='Email required.', required=True)
account_put_args.add_argument('username', type=str, help='Username required.', required=True)
account_put_args.add_argument('password', type=str, help='Password hash required.', required=True)
account_put_args.add_argument('salt', type=str, help='Password salt required.', required=True)

account_update_args = reqparse.RequestParser() # for updating user account
account_update_args.add_argument('email', type=str, help='Email required.', required=True)

simulation_put_args = reqparse.RequestParser()
simulation_put_args.add_argument('simulation_name', type=str, help='Simulation name required.', required=True)
simulation_put_args.add_argument('date_created', type=str, help='Date required.', required=True)
simulation_put_args.add_argument('simulation_description', type=str, required=False)
simulation_put_args.add_argument('drag_coefficient', type=float, help='Drag coefficient required.', required=True)
simulation_put_args.add_argument('gravity_x', type=float, help='Gravity X required.', required=True)
simulation_put_args.add_argument('gravity_y', type=float, help='Gravity Y required.', required=True)
simulation_put_args.add_argument('email', type=str, help='Email required.', required=True)

object_put_args = reqparse.RequestParser()
object_put_args.add_argument('radius', type=int, help='Radius required.', required=True)
object_put_args.add_argument('position_x', type=float, help='Position X required.', required=True)
object_put_args.add_argument('position_y', type=float, help='Position Y required.', required=True)
object_put_args.add_argument('velocity_x', type=float, help='Velocity X required.', required=True)
object_put_args.add_argument('velocity_y', type=float, help='Velocity Y required.', required=True)
object_put_args.add_argument('acceleration', type=float, help='Acceleration required.', required=True)
object_put_args.add_argument('restitution', type=float, help='Restitution required.', required=True)
object_put_args.add_argument('simulation_id', type=int, help='Simulation ID required.', required=True)


# returned resources format
resource_fields = {
    'email': fields.String,
    'username': fields.String,
    'password': fields.String,
    'salt': fields.String
}

resource_fields_simulation = { # attributes of simulation to be displayed to user
    'simulation_id': fields.Integer,
    'simulation_name': fields.String,
    'date_created': fields.String,
    'simulation_description': fields.String
}

resource_fields_object = {
    'simulation_name': fields.String,
    'object_id': fields.Integer,
    'radius': fields.Integer,
    'position_x': fields.Float,
    'position_y': fields.Float,
    'velocity_x': fields.Float,
    'velocity_y': fields.Float,
    'acceleration': fields.Float,
    'restitution': fields.Float,
    'simulation_id': fields.Integer
}


class AccountResource(Resource): # the http interface between the API and the Database
    '''API resource supporting email based GET, PUT, PATCH and DELETE.'''
    # this decorator auto-serializes a returned database model instance into a JSON format
    @marshal_with(resource_fields)
    def get(self, email): # fetching account - sql SELECT
        result = AccountModel.query.get(email)
        if not result:
            abort(404, message='Can\'t get  account because no account with such email.')
        else:
            return result
        
    @marshal_with(resource_fields) # creating account - sql INSERT
    def put(self, email): # the email argument is recieved through the url, other args are passed additionally in dict format
        args = account_put_args.parse_args()
        result = AccountModel.query.get(email)
        if result:
            abort(409, message='Can\'t create new account (duplicate emails).')
        account = AccountModel(email=args['email'], username=args['username'], password=args['password'], salt=args['salt'])
        db.session.add(account)
        db.session.commit()

    @marshal_with(resource_fields)
    def patch(self, email): # updating account - sql UPDATE
        args = account_update_args.parse_args()
        result = AccountModel.query.get(email)
        if not result:
            abort(404, message='Can\'t update account because no account with such email.')
        for field in [('username', result.username), ('password', result.password), ('salt', result.salt)]:
            if args[field[0]] is not None:
                field[1] = args[field[0]]
        db.session.commit()
        return result

    def delete(self, email):
        result = AccountModel.query.get(email)
        if not result:
            abort(404, message='Can\'t delete account because no account with such email.')
        AccountModel.query.filter_by(email=email).delete() # delete all accounts with ID
        db.session.commit()
        return '', 204
    

# a different resource to handle more specific queries
class AccountResourceUsername(Resource):
    '''API resource supporting GET by username'''
    @marshal_with(resource_fields)
    def get(self, username):
        result = AccountModel.query.get(username)
        if not result:
            abort(404, message='Can\'t get account because no account with such username.')
        else:
            return result
        

# a different resource to handle more specific queries
class AccountResourceExclusive(Resource):
    '''API resource supporting GET of specified username which doesn't correspond to specified email.'''
    @marshal_with(resource_fields)
    def get(self, username, email): # a special GET method to check if username is taken
        result = AccountModel.query.filter(
            AccountModel.username == username,
            AccountModel.email != email
        ).first()
        if not result:
            abort(404, message=f"Account with Username '{username}' not found or Email matches.")
        return result
    

class SimulationResource(Resource):
    '''API resource supporting GET, PUT and DELETE of simulation models.'''
    @marshal_with(resource_fields_simulation)
    def get(self, simulation_id):
        result = SimulationModel.query.filter(
            SimulationModel.simulation_id == simulation_id
        ).first()
        if not result:
            abort(404, message='No simulation with such simulation ID.')
        return result
    
    def put(self, simulation_id): # simulation id is automatically generated
        args = simulation_put_args.parse_args()
        # result = SimulationModel.query.get(simulation_id)
        # if result:
        #     abort(409, message='A simulation with that ID already exists.')
        simulation = SimulationModel(
            simulation_name=args['simulation_name'],
            date_created=args['date_created'], simulation_description=args['simulation_description'],
            drag_coefficient=args['drag_coefficient'], gravity_x=args['gravity_x'],
            gravity_y=args['gravity_y'], email=args['email'])
        db.session.add(simulation)
        db.session.commit()
        return {'simulation_id': simulation.simulation_id}

    def delete(self, simulation_id):
        # get ID's of all records in 'simulations' with email
        result = SimulationModel.query.get(simulation_id)
        if not result:
            abort(404, message='Cannot delete simulation because ID doesn\'t exist.')
        # deleting simulation
        SimulationModel.query.filter_by(simulation_id=simulation_id).delete()
        # deleting objects corresponding to simulation
        ObjectModel.query.filter_by(simulation_id=simulation_id).delete()
        db.session.commit()
        return '', 204
    

class SimulationResourceEmail(Resource):
    @marshal_with(resource_fields_simulation)
    def get(self, email):
        result = SimulationModel.query.filter(SimulationModel.email==email
            ).order_by(SimulationModel.simulation_id.desc()).all()
        if not result:
            abort(404, message='No simulation corresponds to specified email.')
        return result
    

class ObjectResource(Resource):
    def get(self, simulation_id): # get a list of all objects with specified simulation ID
        result = db.session.query(
        ObjectModel, SimulationModel).join(
            SimulationModel, ObjectModel.simulation_id == SimulationModel.simulation_id
        ).filter(ObjectModel.simulation_id == simulation_id).all()
        if result:
            data = []
            for record in result:
                part_1, part_2 = record[0], record[1] # part1 is can from 'Objects' and part2 came from 'Simulations'
                joined_row = {
                    'simulation_name': part_2.simulation_name,
                    'drag_coefficient': part_2.drag_coefficient,
                    'gravity_x': part_2.gravity_x,
                    'gravity_y': part_2.gravity_y, 
                    'object_id': part_1.object_id,
                    'radius': part_1.radius,
                    'position_x': part_1.position_x,
                    'position_y': part_1.position_y,
                    'velocity_x': part_1.velocity_x,
                    'velocity_y': part_1.velocity_y,
                    'acceleration': part_1.acceleration,
                    'restitution': part_1.restitution,  
                }
                data.append(joined_row)
            return data
        else: abort(404, message='No objects with specified simulation ID found.')

    def put(self, simulation_id): # simulation id is automatically generated
        args = object_put_args.parse_args()
        # result = ObjectModel.query.get(simulation_id)
        # if result: abort(409, message='Object with ID already exists in database.')
        # add object to database
        sim_object = ObjectModel(
            radius=args['radius'],
            position_x=args['position_x'], position_y=args['position_y'],
            velocity_x=args['velocity_x'], velocity_y=args['velocity_y'],
            acceleration=args['acceleration'], restitution=args['restitution'],
            simulation_id=args['simulation_id']
        )
        db.session.add(sim_object)
        db.session.commit()
        return {'object_id': sim_object.object_id}
        


    
# adding api endpoints
api.add_resource(AccountResource, '/account/<string:email>')
api.add_resource(AccountResourceUsername, '/account/username/<string:username>')
api.add_resource(AccountResourceExclusive, '/account/<string:username>/exclude/<string:email>')
api.add_resource(SimulationResource, '/simulation/<int:simulation_id>') # get simulation by id
api.add_resource(SimulationResourceEmail, '/simulation/email/<string:email>') # get all simulations associated with an account
api.add_resource(ObjectResource, '/object/<int:simulation_id>')

app.run(debug=True) # starting the server



# generate unique ID for simulation
# result = db.session.query(SimulationModel).order_by(SimulationModel.simulation_id.desc()).first()
# unique_id = 0 if not result.simulation_id else result.simulation_id+1